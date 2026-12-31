"""Backtest of the Kalshi 15m Confluence rules on Binance BTCUSDT 1-minute bars.

Usage: python3 backtest.py FOLDER_WITH_BINANCE_1M_ZIPS

Real Kalshi prices are not in this data, so each signal is compared with a "fair
value" (chance of finishing at/above the strike, from recent volatility and time
left). A rule only has an edge if it wins MORE often than fair value + fees.
Strike and settlement use the average price (OHLC/4) of the minute before the
window opens / closes, a stand-in for Kalshi's 60-second index average.
"""
import glob, os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

CORR_LEN, SEARCH, TOPK, THRESH = 30, 2000, 15, 60
ENTRY_MIN, VOL_LEN, EDGE = 8, 60, 0.05
ret = strike_w = close = None


def load(folder):
    files = sorted(glob.glob(os.path.join(folder, "*.zip")))
    if not files:
        sys.exit("no .zip files in " + folder)
    cols = ["t", "open", "high", "low", "close", "volume"]
    d = pd.concat(pd.read_csv(f, header=None, usecols=range(6), names=cols) for f in files)
    d["t"] = np.where(d.t > 1e14, d.t // 1000, d.t) // 60000
    d = d.drop_duplicates("t").set_index("t")
    full = np.arange(d.index[0] - d.index[0] % 15, d.index[-1] + 1)
    print(f"{len(d):,} bars, {len(full) - len(d)} missing (filled forward)")
    d = d.reindex(full)
    d["volume"] = d.volume.fillna(0)
    d["close"] = d.close.ffill().bfill()
    for c in ("open", "high", "low"):
        d[c] = d[c].fillna(d.close)
    return d.iloc[: len(d) // 15 * 15]


def ema(x, n):
    return x.ewm(span=n, adjust=False).mean()


def wma(x, n):
    w = np.arange(n, 0, -1.0)
    out = np.convolve(x, w / w.sum())[: len(x)]
    out[: n - 1] = np.nan
    return out


def hma(x, n):
    raw = 2 * wma(x, n // 2) - wma(x, n)
    return wma(np.nan_to_num(raw, nan=x[0]), round(n ** 0.5))


def ncdf(x):
    from statistics import NormalDist
    grid = np.linspace(-8, 8, 16001)
    tab = np.array([NormalDist().cdf(g) for g in grid])
    return np.interp(x, grid, tab)


def trend(d):
    """Bias from the last closed 15m bar (McGinley baseline + channel)."""
    g = np.arange(len(d)) // 15
    b = d.groupby(g).agg(high=("high", "max"), low=("low", "min"), close=("close", "last"))
    c = b.close.to_numpy()
    e = ema(b.close, 50).to_numpy()
    mg = np.empty(len(c))
    mg[0] = e[0]
    for i in range(1, len(c)):
        mg[i] = mg[i - 1] + (c[i] - mg[i - 1]) / (50 * (c[i] / mg[i - 1]) ** 4)
    pc = b.close.shift(1).fillna(b.close)
    tr = np.maximum(b.high, pc) - np.minimum(b.low, pc)
    r = ema(tr, 50).to_numpy() * 0.2
    bias = np.where(c > mg + r, 1, np.where(c < mg - r, -1, 0))
    return np.concatenate([[0], bias[:-1]])


def forecast(i):
    """% of the best past matches that end above the strike (Next Pivot style)."""
    fl = max(1, 14 - i % 15)
    x = ret[i - CORR_LEN + 1 : i + 1]
    s = np.arange(max(fl, CORR_LEN), SEARCH + 1)
    seg = ret[i - SEARCH - CORR_LEN + 1 : i + 1]
    win = np.lib.stride_tricks.sliding_window_view(seg, CORR_LEN)[SEARCH - s]
    xc = x - x.mean()
    sd = win.std(axis=1) * CORR_LEN ** 0.5
    corr = (win @ xc) / np.where(sd > 0, sd, np.inf)
    best = s[np.argpartition(-corr, TOPK)[:TOPK]]
    end = [close[i] * np.prod(1 + ret[i - b + 1 : i - b + fl + 1]) for b in best]
    return np.mean(np.array(end) > strike_w[i // 15]) * 100


def report(name, idx, side, fair, won):
    """idx: entry bars, side: +1/-1, fair: model price of that side, won: bool."""
    n = len(idx)
    if n < 30:
        print(f"{name:34s} n={n}")
        return
    fee = np.ceil(np.round(7 * fair * (1 - fair), 9)) / 100
    ex = won - fair
    se = ex.std(ddof=1) / n ** 0.5
    print(f"{name:34s} n={n:6d}  won {won.mean():6.1%}  fair {fair.mean():6.1%}  "
          f"edge {ex.mean():+6.2%} +/-{1.96 * se:5.2%}  after fee {(ex - fee).mean():+6.2%}")


def first_per_window(mask):
    m = mask.reshape(-1, 15)
    w = np.flatnonzero(m.any(axis=1))
    return w * 15 + m[w].argmax(axis=1)


def signals(d):
    """All rule inputs for 1-minute bars d (length must be a multiple of 15, starting on :00/:15/:30/:45)."""
    global ret, strike_w, close
    close = d.close.to_numpy(float)
    n = len(close)
    ret = np.zeros(n)
    ret[1:] = close[1:] / close[:-1] - 1
    avg = d[["open", "high", "low", "close"]].mean(axis=1).to_numpy()
    settle = avg[14::15]
    strike_w = np.concatenate([[avg[0]], settle[:-1]])
    k = np.arange(n) % 15
    strike, up = np.repeat(strike_w, 15), np.repeat(settle >= strike_w, 15)

    bias = np.repeat(trend(d), 15)
    hi, lo = hma(d.high.to_numpy(float), 30), hma(d.low.to_numpy(float), 30)
    h = pd.Series(np.where(close > hi, 1.0, np.where(close < lo, -1.0, np.nan)))
    hlv = h.ffill().fillna(0).to_numpy()
    vf, vs = ema(d.volume, 6), ema(d.volume, 13)
    pvo = ((vf - vs) / vs.replace(0, np.nan) * 100).fillna(0)
    vol_ok = ((pvo > 0) & (pvo > ema(pvo, 5))).to_numpy()

    sig = pd.Series(np.log1p(ret)).rolling(VOL_LEN).std(ddof=0).to_numpy()
    z = np.log(close / strike) / np.maximum(sig, 1e-9)
    left = np.maximum(1, 14 - k)
    old = np.clip(ncdf(z / np.sqrt(left)), 0.01, 0.99)
    # the last minute is averaged, which removes 2/3 of a minute of variance
    fair = np.clip(ncdf(z / np.sqrt(np.maximum(left - 2 / 3, 1 / 3))), 0.01, 0.99)
    return dict(k=k, strike=strike, up=up, bias=bias, hlv=hlv, vol_ok=vol_ok, old=old, fair=fair)


def main():
    s = signals(load(sys.argv[1]))
    k, up, bias, hlv, vol_ok, old, fair = (s[x] for x in ("k", "up", "bias", "hlv", "vol_ok", "old", "fair"))
    n = len(k)

    ok = (np.arange(n) > SEARCH + 1000) & (k < ENTRY_MIN)
    print("\nFair value check (bars in the entry window)")
    for nm, p in (("old fair value", old), ("with settlement averaging", fair)):
        print(f"  {nm:27s} Brier {np.mean((p[ok] - up[ok]) ** 2):.5f}  (0.25 = coin flip)")
    for a in np.arange(0, 1, 0.1):
        m = ok & (fair >= a) & (fair < a + 0.1)
        print(f"  model {a:4.0%}-{a + .1:4.0%}: said {fair[m].mean():5.1%}, happened {up[m].mean():5.1%}  n={m.sum()}")

    base = ok & (bias != 0) & (hlv == bias) & vol_ok
    cand = np.flatnonzero(base)
    with Pool(min(os.cpu_count() or 1, 8)) as p:
        prob = np.full(n, np.nan)
        prob[cand] = p.map(forecast, cand, chunksize=500)
    fc = np.where(bias == 1, prob >= THRESH, prob <= 100 - THRESH) & base

    rules = {"Trend only": ok & (bias != 0), "Checks 1,2,4,5": base, "All 5 checks (VERDICT)": fc}
    cut = n * 2 // 3
    print("\nRules vs fair value (first signal per contract). edge = won - fair")
    for nm, mask in rules.items():
        i = first_per_window(mask)
        side = bias[i]
        f = np.where(side == 1, fair[i], 1 - fair[i])
        won = np.where(side == 1, up[i], ~up[i]).astype(float)
        report(nm, i, side, f, won)
        for lab, m in (("  first 2/3 of data", i < cut), ("  last 1/3 of data", i >= cut)):
            report(lab, i[m], side[m], f[m], won[m])


if __name__ == "__main__":
    main()
