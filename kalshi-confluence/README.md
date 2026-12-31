# Kalshi 15m Confluence (TradingView indicator)

A single indicator that runs all of the checks together on a **1-minute** BTC/ETH chart
and gives one answer for the current 15-minute Kalshi contract.

| # | Check | Based on | Default |
|---|-------|----------|---------|
| 1 | 15m trend (last closed 15m bar vs McGinley channel) | SSL Hybrid baseline | McGinley 50, channel 0.2 |
| 2 | 1m SSL direction agrees with the trend | SSL Hybrid | HMA 30 |
| 3 | Pattern forecast to expiry: % of best historical matches ending above the strike | Next Pivot idea | Pearson, % change, length 30, 2000 bars, top 15 |
| 4 | Volume rising (PVO > 0 and above its signal) | PVO | 6 / 13 / 5 |
| 5 | Still early in the contract | - | first 8 minutes |

The forecast length is set automatically to the **bars left until the contract expires**.

## Checklist table (top right)
- **Time left / Strike**: strike defaults to the price at the start of the 15-minute window.
  Type Kalshi's strike into the settings if your contract uses a different one.
- **VERDICT**: all five checks must agree **and** the price must be cheap enough.
  `BUY` only appears after you type Kalshi's live price into the settings.
  Without it you see `only if cheap` and the most you should pay.
- **Fair value**: chance of finishing above/below the strike, from recent volatility and time left.
- **Kalshi price**: the most to pay, after the fee and your safety margin.
- **Edge after fee**: estimated profit per contract at the price you typed. Retype it for every contract.
- **Bet size**: quarter Kelly, capped at 1% of the bankroll you enter. Off by default.
- **SCORECARD**: `won` vs `needs`. "Needs" is fair value plus fee. Green only if the rule beats that by more than luck.

On the chart:
- Blue/red step line + grey band = 15m baseline and chop zone
- Thin line = 1m SSL
- Yellow = strike
- Dashed line = projected path to expiry
- Small triangles = past setups (checks 1, 2, 4, 5 only; the forecast is computed on the live bar)

## Install
The TradingView phone app can't edit Pine scripts, so do this once in a browser at tradingview.com:
1. Open a chart, then open **Pine Editor** at the bottom.
2. Delete what's there, then paste in the contents of `kalshi_15m_confluence.pine`.
3. Click **Save**, then **Add to chart**.
4. In the phone app: **Indicators → Personal / My scripts → Kalshi 15m Confluence**.

Use it on **COINBASE:BTCUSD** (or ETHUSD) on the **1-minute** chart.

Alerts: **Create alert → Condition: Kalshi 15m Confluence → "Any alert() function call"**.

## Backtest: the checks alone have no edge
`backtest.py` ran the rules on one year of Binance BTCUSDT 1-minute bars (Dec 2025 - Nov 2026).

| Rule | Contracts | Won | Fair value | Edge before fee | After fee |
|---|---|---|---|---|---|
| Trend only | 33,135 | 48.7% | 49.9% | -1.2 pts | -3.2 pts |
| Checks 1, 2, 4, 5 | 16,064 | 62.6% | 64.1% | -1.4 pts | -3.3 pts |
| All 5 checks | 12,658 | 69.3% | 71.0% | -1.7 pts | -3.4 pts |

Winning 69% sounds great, but by then the fair price is already about 71 cents.
The fair value itself was well calibrated (within about 2 points in every price range),
so the only possible edge is **paying clearly less than fair value**. That is not proven:
this data has no real Kalshi prices, and strike/settlement are approximated from one exchange.

Run it: download BTCUSDT 1m monthly zips from data.binance.vision, then
`python3 backtest.py FOLDER` (needs numpy and pandas).

## Price recorder: is Kalshi ever cheap enough?
`recorder.py` saves real Kalshi YES/NO prices next to the bot's fair value, then works out
what you would have made after fees. It only reads public prices: no login, and it can't place orders.

Run it on a computer with Python (`pip install numpy pandas`), from this folder:

1. `python3 recorder.py history --days 30` fills in past weeks from Kalshi's public price history.
2. `python3 recorder.py record` keeps recording live, once a minute. Leave it running.
3. `python3 recorder.py report` shows the results.

Add `--coin ETH` for Ethereum. Files are saved in `data/`, which is not uploaded to GitHub.

In the report, trust a profit only if there are 200+ trades, the whole 95% range is above zero,
**and** "1 min late" is still positive. Otherwise it was probably luck or a price you couldn't have got.
It uses Coinbase prices, while Kalshi settles on a multi-exchange index, and it assumes
one contract is available at the quoted price.

### Result on real Kalshi prices (BTC, 8 Nov - 23 Dec 2026, 4,273 contracts)
| Strategy | Trades | Won | Avg paid | Profit per contract after fees | 95% range |
|---|---|---|---|---|---|
| 5 checks, any price | 1,599 | 71% | 71c | -1.5c | -3.7 to +0.6 |
| 5 checks + cheap (the bot's BUY) | 232 | 77% | 77c | -1.5c | -6.7 to +3.7 |
| Cheap only, no checks | 1,228 | 49% | 47c | 0.0c | -2.4 to +2.4 |

**No proven edge.** Kalshi's own price predicted results about as well as the bot's fair value, or slightly better.
Kalshi moves older contracts to a separate archive after roughly 7 weeks, which `history` does not read.

## Limit orders: better than paying the asking price, but not proven
`limit_orders.py` simulates orders that wait at the best buying price instead of paying the asking price.
Kalshi's API lists no maker fee for this series. Run `history` first, then:
`python3 limit_orders.py fetch` and `python3 limit_orders.py report`.

Same 4,273 BTC contracts. "Sure fill" counts only trades at a worse price than ours. "Best case" assumes
we were first in the queue. The truth is in between. Profit is in cents per filled contract (95% range).

| Strategy | Sure fill | Best case |
|---|---|---|
| 5 checks, order waits 1 min | 0.0 (-2.2 to +2.1) | +1.1 (-1.0 to +3.3) |
| 5 checks, order waits 3 min | +0.4 (-1.8 to +2.6) | +1.1 (-1.0 to +3.3) |
| Bid when 3c+ below fair value | +0.6 (-0.9 to +2.0) | +1.9 (+0.5 to +3.4) |
| **Bid when 5c+ below fair value** | **+1.6 (-0.1 to +3.3)** | **+2.7 (+1.0 to +4.4)** |
| Always bid the favourite | -1.1 (-2.6 to +0.3) | +0.1 (-1.3 to +1.6) |
| Always bid the underdog | -0.4 (-1.9 to +1.0) | +0.6 (-0.9 to +2.0) |

The 5c rule is the first promising result, not proof: its cautious range still includes zero, and it is
the best of six strategies tried, so some of it is probably luck. It needs to repeat on new data.

## Fixed on 31 Dec 2026
- **Pattern forecast:** it compared this chart's own price with a strike averaged over four exchanges. In a test with a $60 gap it said 60% where the right answer was 93%.
  It now uses the averaged price, and a tie counts as YES, as on Kalshi.
- **ROC reset:** the "ran hot" check skipped candles, so its scorecard row was wrong. It is now worked out on every candle.
- Checked against `backtest.py` on 6,000 made-up candles: SSL, volume, strike, fair value, ROC and forecast match. The trend matches on 99.7% of candles.
- The three Python tools do not use these two parts, so the results above do not change.

## Honest caveats
- This uses quantitative ("quant") math, not quantum computing. TradingView can't run quantum hardware.
- If the bot says Kalshi is far off fair value, the bot may be the one that's wrong.
- Short-term crypto direction is close to random. Paper trade several hundred contracts first,
  writing down the price you would have paid.
- The forecast is a pattern match, not a prediction.
