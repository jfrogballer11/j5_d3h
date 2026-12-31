"""Records real Kalshi 15-minute crypto prices next to the bot's fair value.

  python3 recorder.py history --days 30   fill in past weeks from Kalshi's public history
  python3 recorder.py record              keep recording live, once a minute (Ctrl+C stops)
  python3 recorder.py report              did the bot find prices cheap enough to profit?

Add --coin ETH for Ethereum. Needs: pip install numpy pandas
Only reads public prices. It has no Kalshi login and cannot place orders.
"""
import argparse, csv, json, os, random, sys, time
import urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import backtest as B

KALSHI = os.environ.get("KALSHI_URL", "https://external-api.kalshi.com/trade-api/v2")
COINBASE = os.environ.get("COINBASE_URL", "https://api.exchange.coinbase.com")
HERE = os.path.dirname(os.path.abspath(__file__))
WARMUP = 4500          # minutes of bars needed before the first usable signal
EDGE = 0.05            # safety margin, same as the indicator default
FIELDS = ["minute", "ticker", "source", "strike", "coin_price", "coin_ref", "fair_yes",
          "yes_ask", "no_ask", "trend", "ssl", "volume_ok", "matches_above", "setup"]


def get(url, tries=10, **params):
    if params:
        url += "?" + urllib.parse.urlencode(params, safe=",")
    for attempt in range(tries):
        wait = min(2 ** attempt, 20)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "price-recorder/1.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500:
                raise
            err = e
            if e.code == 429:              # wait as long as the site asks, plus a little
                try:
                    wait = float(e.headers.get("x-ratelimit-reset") or e.headers.get("retry-after") or wait)
                except ValueError:
                    pass
                wait = min(wait, 60) + random.uniform(0.5, 3)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            err = e
        time.sleep(wait)
    raise RuntimeError(f"no answer from {urllib.parse.urlsplit(url).netloc}: {err}")


def ts(iso):
    return int(datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp())


def cents(x):
    """Kalshi dollar string -> float, or nan when there is no real quote."""
    v = float(x) if x not in (None, "") else np.nan
    return v if 0 < v < 1 else np.nan


# ---------- coin prices ----------
def bars(coin, start, end):
    """Closed 1-minute bars for minutes start..end-1 (minutes since 1970)."""
    rows, a = {}, start
    iso = lambda m: datetime.fromtimestamp(m * 60, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    while a < end:
        b = min(a + 300, end)
        for t, lo, hi, op, cl, vol in get(f"{COINBASE}/products/{coin}-USD/candles",
                                          granularity=60, start=iso(a), end=iso(b - 1)):
            rows[t // 60] = (op, hi, lo, cl, vol)
        a = b
        time.sleep(0.15)
    d = pd.DataFrame.from_dict(rows, orient="index", columns=["open", "high", "low", "close", "volume"])
    return d[(d.index >= start) & (d.index < end)].sort_index().astype(float)


def fill(d, start, end):
    """Whole 15-minute blocks from start; minutes without trades repeat the last price."""
    d = d.reindex(np.arange(start, end))
    d["close"] = d.close.ffill().bfill()
    d["volume"] = d.volume.fillna(0)
    for c in ("open", "high", "low"):
        d[c] = d[c].fillna(d.close)
    return d


# ---------- one log row ----------
def make_row(s, d, i, market, yes_ask, no_ask, source):
    """i = position of the last closed bar. The decision is made when that bar closes."""
    bias, base = int(s["bias"][i]), False
    base = bias != 0 and s["hlv"][i] == bias and bool(s["vol_ok"][i]) and s["k"][i] < B.ENTRY_MIN
    prob = B.forecast(i) if base else np.nan
    setup = bias if base and (prob >= B.THRESH if bias == 1 else prob <= 100 - B.THRESH) else 0
    num = lambda v, n=4: "" if v is None or np.isnan(v) else round(float(v), n)
    return dict(minute=int(d.index[i]) + 1, ticker=market["ticker"], source=source,
                strike=market.get("floor_strike") or "", coin_price=num(d.close.iloc[i], 2),
                coin_ref=num(s["strike"][i], 2), fair_yes=num(s["fair"][i]), yes_ask=num(yes_ask),
                no_ask=num(no_ask), trend=bias, ssl=int(s["hlv"][i]), volume_ok=int(s["vol_ok"][i]),
                matches_above=num(prob, 1), setup=setup)


class Log:
    def __init__(self, coin):
        folder = os.path.join(HERE, "data")
        os.makedirs(folder, exist_ok=True)
        self.path = os.path.join(folder, f"{coin}_prices.csv")
        self.results_path = os.path.join(folder, f"{coin}_results.csv")

    def _append(self, path, fields, rows):
        new = not os.path.exists(path)
        with open(path, "a", newline="") as f:
            w = csv.DictWriter(f, fields)
            if new:
                w.writeheader()
            w.writerows(rows)

    def rows(self):
        return pd.read_csv(self.path) if os.path.exists(self.path) else pd.DataFrame(columns=FIELDS)

    def results(self):
        if not os.path.exists(self.results_path):
            return {}
        r = pd.read_csv(self.results_path)
        return dict(zip(r.ticker, r.result))

    def add(self, rows):
        self._append(self.path, FIELDS, rows)

    def add_results(self, markets):
        have = self.results()
        self._append(self.results_path, ["ticker", "result"],
                     [dict(ticker=m["ticker"], result=m["result"]) for m in markets
                      if m.get("result") in ("yes", "no") and m["ticker"] not in have])


def is_15m(m):
    """Skip anything that isn't a plain 'at or above the strike' 15-minute market."""
    return ts(m["close_time"]) - ts(m["open_time"]) == 900 and m.get("strike_type") in (
        None, "greater", "greater_or_equal")


# ---------- commands ----------
def history(coin, days):
    log, series = Log(coin), f"KX{coin}15M"
    now = int(time.time()) // 900 * 15
    begin = now - days * 1440
    print(f"Finding {series} contracts from the last {days} days...")
    markets, cursor = {}, ""
    while True:
        p = dict(series_ticker=series, min_close_ts=begin * 60, max_close_ts=now * 60, limit=1000)
        if cursor:
            p["cursor"] = cursor
        r = get(f"{KALSHI}/markets", **p)
        markets.update({m["ticker"]: m for m in r["markets"]})
        cursor = r.get("cursor")
        if not cursor or not r["markets"]:
            break
    done = [m for m in markets.values() if is_15m(m) and m.get("result") in ("yes", "no")]
    done.sort(key=lambda m: m["close_time"])
    if not done:
        sys.exit("Kalshi returned no finished contracts for that period.")
    first = ts(done[0]["open_time"]) // 60
    print(f"{len(done)} finished contracts. Loading {coin} prices (about 1 request per 5 hours)...")
    start = first - WARMUP
    raw = bars(coin, start, now)
    d = fill(raw, start, now)
    print(f"{len(raw)} bars, {len(d) - len(raw)} empty minutes")
    s = B.signals(d)
    old = log.rows()
    seen = set(zip(old.ticker, old.minute))
    log.add_results(done)
    counts = old.ticker.value_counts()
    done = [m for m in done if counts.get(m["ticker"], 0) < 14]
    print(f"{len(done)} contracts still to fetch")
    total = 0
    for c in range(0, len(done), 25):          # Kalshi limit: 10,000 candles per request
        part = done[c : c + 25]
        if ts(part[-1]["close_time"]) - ts(part[0]["open_time"]) > 25 * 900:
            groups = [[m] for m in part]       # gap in trading: ask one at a time
        else:
            groups = [part]
        rows = []
        for g in groups:
            r = get(f"{KALSHI}/markets/candlesticks", market_tickers=",".join(m["ticker"] for m in g),
                    start_ts=ts(g[0]["open_time"]), end_ts=ts(g[-1]["close_time"]), period_interval=1)
            time.sleep(0.1)
            quotes = {x["market_ticker"]: x["candlesticks"] for x in r["markets"]}
            for m in g:
                o, ya, na = ts(m["open_time"]) // 60, np.nan, np.nan
                by_min = {q["end_period_ts"] // 60: q for q in quotes.get(m["ticker"], [])}
                for minute in range(o + 1, o + 15):
                    q = by_min.get(minute)
                    if q:                      # no candle = quote unchanged
                        ya = cents((q.get("yes_ask") or {}).get("close_dollars"))
                        yb = cents((q.get("yes_bid") or {}).get("close_dollars"))
                        na = 1 - yb            # buying NO = selling to the YES bid
                    if (m["ticker"], minute) in seen or (np.isnan(ya) and np.isnan(na)):
                        continue
                    rows.append(make_row(s, d, minute - 1 - start, m, ya, na, "history"))
        log.add(rows)
        total += len(rows)
        print(f"\r{min(c + 25, len(done))}/{len(done)} contracts, {total} rows", end="", flush=True)
    print(f"\nSaved to {log.path}")


def record(coin, loops=None):
    log, series = Log(coin), f"KX{coin}15M"
    raw, open_tickers, n = None, set(), 0
    waiting = set(log.rows().ticker) - set(log.results())
    print(f"Recording {series} every minute. Ctrl+C stops it.")
    while loops is None or n < loops:
        n += 1
        if os.environ.get("RECORDER_NOW") is None:
            time.sleep(60 - time.time() % 60 + 2)   # just after the bar closes
        now = int(os.environ.get("RECORDER_NOW") or time.time())
        minute = now // 60
        try:
            r = get(f"{KALSHI}/markets", tries=4, series_ticker=series, status="open", limit=20)
            on_time = os.environ.get("RECORDER_NOW") or time.time() - minute * 60 < 20
            live = [m for m in r["markets"] if is_15m(m) and ts(m["open_time"]) <= now < ts(m["close_time"])]
            start = minute // 15 * 15 - WARMUP
            have = start if raw is None else max(start, int(raw.index[-1]) - 2)
            for attempt in range(6):                # the newest bar can arrive a little late
                # Coinbase caches each exact request, so widen the range to get a fresh answer
                have = have if attempt == 0 else max(start, min(have, minute - 5) - 1)
                new = bars(coin, have, minute)
                raw = new if raw is None else pd.concat([raw[raw.index < have], new])
                if len(raw) and raw.index[-1] == minute - 1:
                    break
                time.sleep(1)
            else:
                print("  newest price bar is missing, skipping this minute")
                continue
            raw = raw[raw.index >= start]
            if live and minute % 15 and not on_time:
                print("  Kalshi answered too late for a fair comparison, skipping this minute", flush=True)
            elif live and minute % 15:
                m = live[0]
                d = fill(raw, start, minute // 15 * 15 + 15)   # future minutes are padding only
                row = make_row(B.signals(d), d, minute - 1 - start, m,
                               cents(m.get("yes_ask_dollars")), cents(m.get("no_ask_dollars")), "live")
                log.add([row])
                waiting.add(m["ticker"])
                print(f"{datetime.fromtimestamp(now):%H:%M}  {m['ticker']}  YES {row['yes_ask']}  NO {row['no_ask']}"
                      f"  fair YES {row['fair_yes']}  setup {({1: 'YES', -1: 'NO', 0: '-'})[row['setup']]}", flush=True)
            done = sorted(waiting - {m["ticker"] for m in live})[:100]
            if done and minute % 5 == 0:
                ms = get(f"{KALSHI}/markets", tickers=",".join(done))["markets"]
                log.add_results(ms)
                waiting -= {m["ticker"] for m in ms if m.get("result") in ("yes", "no")}
        except (RuntimeError, urllib.error.HTTPError) as e:
            print("  problem, will try again next minute:", e, flush=True)


def fee(p):
    return np.ceil(np.round(7 * p * (1 - p), 9)) / 100


def analyse(df):
    """Adds the price you'd pay now and one minute later for each side."""
    df = df.sort_values(["ticker", "minute", "source"]).drop_duplicates(["ticker", "minute"], keep="last").copy()
    nxt = df[["ticker", "minute", "yes_ask", "no_ask"]].copy()
    nxt["minute"] -= 1
    return df.merge(nxt, on=["ticker", "minute"], how="left", suffixes=("", "_late"))


def trades(df, side, cheap):
    """First qualifying minute per contract -> cost and profit per contract in dollars."""
    ask = np.where(side == 1, df.yes_ask, df.no_ask)
    late = np.where(side == 1, df.yes_ask_late, df.no_ask_late)
    fair = np.where(side == 1, df.fair_yes, 1 - df.fair_yes)
    edge = fair - ask - fee(ask)
    pick = (side != 0) & ~np.isnan(ask) & ((edge >= EDGE) if cheap else True)
    t = df[pick].assign(side=side[pick], ask=ask[pick], late=late[pick]).drop_duplicates("ticker")
    t["won"] = np.where(t.side == 1, t.result == "yes", t.result == "no").astype(float)
    t["profit"] = t.won - t.ask - fee(t.ask)
    t["profit_late"] = t.won - t.late - fee(t.late)
    return t


def report(coin):
    log = Log(coin)
    df = log.rows()
    if df.empty:
        sys.exit("Nothing recorded yet. Run history or record first.")
    df = analyse(df)
    df["result"] = df.ticker.map(log.results())
    df = df.dropna(subset=["result", "fair_yes"])
    if df.empty:
        sys.exit("No finished contracts yet.")
    when = lambda m: datetime.fromtimestamp(m * 60, timezone.utc).strftime("%Y-%m-%d")
    print(f"{coin}: {df.ticker.nunique()} finished contracts, {when(df.minute.min())} to {when(df.minute.max())}\n")

    q = df.dropna(subset=["yes_ask", "no_ask"])
    y, mid = (q.result == "yes").astype(float), (q.yes_ask + 1 - q.no_ask) / 2
    print("Who predicts better? (lower = better, 0.25 = coin flip)")
    print(f"  Kalshi price {((mid - y) ** 2).mean():.4f}   bot fair value {((q.fair_yes - y) ** 2).mean():.4f}")
    print(f"  Average gap between YES buy and sell price: {100 * (q.yes_ask + q.no_ask - 1).mean():.1f} cents\n")

    df = df[df.minute % 15 <= B.ENTRY_MIN].reset_index(drop=True)
    setup = df.setup.to_numpy()
    ey = df.fair_yes - df.yes_ask - fee(df.yes_ask)
    en = 1 - df.fair_yes - df.no_ask - fee(df.no_ask)
    either = np.where(ey.fillna(-9) >= en.fillna(-9), 1, -1)
    print("Profit per contract after fees, in cents (one trade per contract at most)")
    print(f"{'':32s}{'trades':>7s}{'won':>7s}{'paid':>7s}{'profit':>9s}{'95% range':>18s}{'1 min late':>12s}")
    for name, side, cheap in (("5 checks, any price", setup, False),
                              ("5 checks + cheap (bot's BUY)", setup, True),
                              ("Cheap only, no checks", either, True)):
        t = trades(df, side, cheap)
        n = len(t)
        if n < 2:
            print(f"{name:32s}{n:7d}")
            continue
        p, e = 100 * t.profit.mean(), 196 * t.profit.std() / n ** 0.5
        print(f"{name:32s}{n:7d}{t.won.mean():7.0%}{100 * t.ask.mean():6.0f}c{p:+8.1f}c"
              f"{f'{p - e:+.1f} to {p + e:+.1f}':>18s}{100 * t.profit_late.mean():+11.1f}c")
        if cheap:
            pl = 100 * t.profit_late.mean() - 196 * t.profit_late.std() / max(t.profit_late.count(), 1) ** 0.5
            verdict = ("too few trades to judge" if n < 200
                       else "ahead by more than luck, even one minute late" if p - e > 0 and pl > 0
                       else "NOT proven: the profit doesn't clearly survive a one-minute delay" if p - e > 0
                       else "losing" if p + e < 0 else "could be luck, no proven edge")
            print(f"{'':4s}-> {verdict}")
    print("\n'1 min late' = same trades, bought at the next minute's price. If profit disappears there,"
          "\nthe edge was only a stale quote you couldn't really have bought.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["history", "record", "report"])
    ap.add_argument("--coin", default="BTC", type=str.upper)
    ap.add_argument("--days", default=30, type=int)
    a = ap.parse_args()
    try:
        {"history": lambda: history(a.coin, a.days), "record": lambda: record(a.coin),
         "report": lambda: report(a.coin)}[a.command]()
    except RuntimeError as e:
        sys.exit(f"\nStopped: {e}\nAnything already saved is kept. Run the same command later to continue.")
    except KeyboardInterrupt:
        print("\nStopped. Everything recorded so far is saved.")
