"""Tests waiting limit orders (instead of paying the asking price) on recorded Kalshi prices.

  python3 limit_orders.py fetch     get each minute's traded high/low for the recorded contracts
  python3 limit_orders.py report    simulate the orders

Run "recorder.py history" first. Add --coin ETH for Ethereum.

How it works: at the end of a minute the order is placed at the best buying price (never
crossing the spread). It is judged ONLY on trades in later minutes, two ways:
  sure fill  = somebody traded at a price WORSE than ours, so our order must have been filled
  best case  = somebody traded at exactly our price, as if we were first in the queue
The truth lies between. No fee: Kalshi lists this series as "quadratic" (no maker fee).
"""
import argparse, csv, os, sys, time
import numpy as np
import pandas as pd
import backtest as B
import recorder as R

COLS = ["ticker", "minute", "trade_low", "trade_high", "volume"]


def candle_path(coin):
    return os.path.join(R.HERE, "data", f"{coin}_trades.csv")


def fetch(coin):
    rows, path = R.Log(coin).rows(), candle_path(coin)
    if rows.empty:
        sys.exit("Run recorder.py history first.")
    opens = (rows.groupby("ticker").minute.min() // 15 * 15).sort_values()
    if os.path.exists(path):
        opens = opens[~opens.index.isin(pd.read_csv(path).ticker)]
    print(f"{len(opens)} contracts to fetch", flush=True)
    groups, cur = [], []
    for t, o in opens.items():
        if cur and (len(cur) == 25 or o - cur[0][1] >= 375):
            groups.append(cur)
            cur = []
        cur.append((t, o))
    groups += [cur] if cur else []
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(COLS)
        for n, g in enumerate(groups, 1):
            r = R.get(f"{R.KALSHI}/markets/candlesticks", market_tickers=",".join(t for t, _ in g),
                      start_ts=g[0][1] * 60, end_ts=(g[-1][1] + 15) * 60, period_interval=1)
            for m in r["markets"]:
                for c in m["candlesticks"]:
                    p = c.get("price") or {}
                    if p.get("low_dollars"):
                        w.writerow([m["market_ticker"], c["end_period_ts"] // 60, p["low_dollars"],
                                    p["high_dollars"], c["volume_fp"]])
            f.flush()
            print(f"{n}/{len(groups)}", flush=True)
            time.sleep(0.2)


def load(coin):
    """One row per contract; arrays [contract, minute 0..15]. Index m = minute that ENDS at open+m."""
    log = R.Log(coin)
    d = log.rows().sort_values(["ticker", "minute", "source"]).drop_duplicates(["ticker", "minute"], keep="last")
    res = log.results()
    d = d[d.ticker.isin(res)]
    tr = pd.read_csv(candle_path(coin)).drop_duplicates(["ticker", "minute"])
    d = d[d.ticker.isin(tr.ticker)]
    op = (d.groupby("ticker").minute.min() // 15 * 15).sort_values()
    ix = pd.Series(np.arange(len(op)), index=op.index)

    def grid(f, col, empty):
        a = np.full((len(op), 16), empty)
        i = f.ticker.map(ix)
        ok = i.notna()
        i, m = i[ok].astype(int), (f.minute[ok] - f.ticker[ok].map(op)).astype(int)
        keep = (m >= 0) & (m <= 15)
        a[i[keep], m[keep]] = f[col][ok][keep]
        return a

    g = {c: grid(d, c, np.nan) for c in ("fair_yes", "yes_ask", "no_ask")}
    g["setup"] = grid(d, "setup", 0.0)
    g["low"], g["high"] = grid(tr, "trade_low", np.inf), grid(tr, "trade_high", -np.inf)
    g["yes"] = np.array([res[t] == "yes" for t in op.index], float)
    g["open"] = op.to_numpy()
    return g


def bid(g, side):
    return 1 - g["no_ask"] if side == 1 else 1 - g["yes_ask"]


def simulate(g, side_at, price_at, hold, sure):
    """side_at/price_at: [contract, minute] order wanted at the end of that minute (side 0 = none).
    Each order rests for `hold` minutes, then the current one replaces it. First fill ends the contract."""
    n = len(g["yes"])
    side, px = np.zeros(n), np.full(n, np.nan)      # filled trades
    placed = np.zeros(n, bool)
    o_side, o_px, o_end = np.zeros(n), np.full(n, np.nan), np.zeros(n)
    for m in range(1, 15):
        # 1) new orders at the end of minute m
        if m <= B.ENTRY_MIN:
            want = (side == 0) & ((o_side == 0) | (o_end <= m)) & (side_at[:, m] != 0) & ~np.isnan(price_at[:, m])
            want &= (price_at[:, m] >= 0.01) & (price_at[:, m] <= 0.99)
            gone = (o_side != 0) & (o_end <= m)
            o_side[gone] = 0
            o_side[want], o_px[want], o_end[want] = side_at[want, m], price_at[want, m], m + hold
            placed |= want
        else:
            o_side[(o_side != 0) & (o_end <= m)] = 0
        # 2) trades during minute m+1
        lo = np.where(o_side == 1, g["low"][:, m + 1], 1 - g["high"][:, m + 1])   # price of our side
        hit = (lo < o_px - 1e-9) if sure else (lo <= o_px + 1e-9)
        hit &= (o_side != 0) & (side == 0)
        side[hit], px[hit] = o_side[hit], o_px[hit]
        o_side[hit] = 0
    return side, px, placed


def strategies(g):
    s, f = g["setup"], g["fair_yes"]
    yb, nb = bid(g, 1), bid(g, -1)
    at = lambda side: np.where(side == 1, yb, np.where(side == -1, nb, np.nan))
    fair = lambda side: np.where(side == 1, f, 1 - f)
    out = {"5 checks: wait 1 min": (s, at(s), 1), "5 checks: wait 3 min": (s, at(s), 3)}
    for e in (0.03, 0.05):
        # quote whichever side is further below fair value, at the best bid
        side = np.where(np.nan_to_num(f - yb, nan=-9) >= np.nan_to_num(1 - f - nb, nan=-9), 1.0, -1.0)
        side = np.where(fair(side) - at(side) >= e, side, 0)
        out[f"Bid {e * 100:.0f}c+ below fair value"] = (side, at(side), 1)
    fav = np.where(np.isnan(yb), 0, np.where(yb >= 0.5, 1.0, -1.0))
    out["Always bid the favourite"] = (fav, at(fav), 1)
    out["Always bid the underdog"] = (-fav, at(-fav), 1)
    return out


def one_minute_late(g, side_at):
    """Same decisions acted on a minute later, joining the best bid at THAT moment."""
    s = np.zeros_like(side_at)
    s[:, 2:] = side_at[:, 1:-1]
    return s, np.where(s == 1, bid(g, 1), np.where(s == -1, bid(g, -1), np.nan))


def stats(side, px, yes, keep):
    k = keep & (side != 0)
    won = np.where(side == 1, yes, 1 - yes)[k]
    return won, 100 * (won - px[k])


def report(coin):
    g = load(coin)
    n = len(g["yes"])
    late = np.arange(n) >= n * 2 // 3
    every = np.ones(n, bool)
    print(f"{coin}: {n} contracts. Profit in cents per filled contract, no maker fee.\n")
    print(f"{'':28s}{'':10s}{'fills':>6s}{'filled':>8s}{'won':>6s}{'paid':>6s}{'profit':>8s}"
          f"{'95% range':>16s}{'first 2/3':>11s}{'last 1/3':>10s}{'1 min late (range)':>24s}")
    for name, (sd, pr, hold) in strategies(g).items():
        for lab, sure in (("sure fill", True), ("best case", False)):
            side, px, placed = simulate(g, sd, pr, hold, sure)
            won, p = stats(side, px, g["yes"], every)
            if len(p) < 30:
                print(f"{name:28s}{lab:10s}{len(p):6d}")
                continue
            e = 1.96 * p.std(ddof=1) / len(p) ** 0.5
            a, b = (stats(side, px, g["yes"], x)[1].mean() for x in (~late, late))
            ls, lp, _ = simulate(g, *one_minute_late(g, sd), hold, sure)
            q = stats(ls, lp, g["yes"], every)[1]
            c, ce = q.mean(), 1.96 * q.std(ddof=1) / len(q) ** 0.5
            print(f"{name if sure else '':28s}{lab:10s}{len(p):6d}{len(p) / placed.sum():8.0%}{won.mean():6.0%}"
                  f"{100 * px[side != 0].mean():5.0f}c{p.mean():+7.1f}c{f'{p.mean() - e:+.1f} to {p.mean() + e:+.1f}':>16s}"
                  f"{a:+10.1f}c{b:+9.1f}c{f'{c:+.1f}c ({c - ce:+.1f} to {c + ce:+.1f})':>24s}")
    print("\nWhat happens to 5-check orders that wait 3 minutes (sure fill)")
    sd, pr, hold = strategies(g)["5 checks: wait 3 min"]
    side, px, placed = simulate(g, sd, pr, hold, True)
    first = np.where((sd[:, 1:9] != 0).any(1), sd[np.arange(n), 1 + (sd[:, 1:9] != 0).argmax(1)], 0)
    w = np.where(first == 1, g["yes"], 1 - g["yes"])
    print(f"  signal was right when filled:   {w[placed & (side != 0)].mean():.0%}")
    print(f"  signal was right when NOT filled: {w[placed & (side == 0)].mean():.0%}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["fetch", "report"])
    ap.add_argument("--coin", default="BTC", type=str.upper)
    a = ap.parse_args()
    try:
        {"fetch": fetch, "report": report}[a.command](a.coin)
    except RuntimeError as e:
        sys.exit(f"Stopped: {e}\nProgress is saved. Run the same command later to continue.")
