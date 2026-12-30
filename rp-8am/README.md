# 8AM Break and Retest

TradingView strategy (`rp_8am.pine`) for Micro Nasdaq futures (**MNQ1!**) on 1, 5 or 15-minute charts. No settings.
Coded from the rules RP Profits gives in "The 'One Candle' Futures Strategy I Will Use For Life". Not made or approved by RP Profits, who
trades it on the S&P and says to keep it there. The S&P version is in commit `b10af1d`.

## Rules
1. Box = high and low of the 8:00-8:15 am New York candle. Skip the day if it is under 0.07% or over 0.29% of the price
   (his 5 and 20 S&P points, resized).
2. A 5-minute candle closes outside the box (the break).
3. From 9:30, price returns to the broken edge and a 5-minute candle closes back outside (yellow candle). Enter at the next open.
4. Stop 1 point past the other side of the box, take profit 3x the risk, no new trades after 11:00, one trade a day, 1 contract, out by 4:00 pm.

1 and 5-minute charts take the same entries. A 15-minute chart waits for its own candle to close, so it can enter later or skip a trade.

**Our choices where the video leaves it open:** edge instead of middle, 9:30 start (he allows 8:30), 1 point of wiggle room, 4:00 pm exit, 1 contract.
**Not coded:** targets at untested session highs and lows, several take-profits, skipping setups by judgment.

## Tests (real MNQ prices, May 2019 to Dec 2026, 1 contract, fees and slippage included)
| Chart | Trades | Win rate | Result | Worst drop |
|---|---|---|---|---|
| 1 and 5 minutes | 1,082 | 28% | -$4,244 | $6,624 |
| 15 minutes | 1,016 | 32% | +$1,610 | $4,622 |

Neither result is far enough from zero to call an edge. The claimed 60% win rate was not reproduced.
