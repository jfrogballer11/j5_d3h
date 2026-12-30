# 8AM Break and Retest

TradingView strategy (`rp_8am.pine`) for Micro S&P futures (**MES1!**), 5-minute chart (1-minute also works). No settings.
Coded from the rules RP Profits gives in "The 'One Candle' Futures Strategy I Will Use For Life". Not made or approved by RP Profits.

## Rules
1. Box = high and low of the 8:00-8:15 am New York candle. Skip the day if it is under 5 or over 20 points.
2. A 5-minute candle closes outside the box (the break).
3. From 9:30, price returns to the broken edge and a 5-minute candle closes back outside (yellow candle). Enter at the next open.
4. Stop 1 point past the other side of the box, target 3x the risk, no new trades after 11:00, one trade a day, 1 contract.

**Our choices where the video leaves it open:** edge instead of middle, 9:30 start (he allows 8:30), 1 point of wiggle room, 4:00 pm exit, 1 contract.
**Not coded:** targets at untested session highs and lows, several take-profits, skipping setups by judgment.

## Tests (S&P index prices, 2005 to May 2020, fees and slippage included, in multiples of the risk)
| Version | Trades | Win rate | Total |
|---|---|---|---|
| These rules, 5-20 points | 167 | 35% | +22R (2013-2020: +2R) |
| Box limits scaled to the price level | 1,575 | 28% | -160R (2013-2020: 0R) |

Real S&P futures and anything after May 2020 have not been tested. The claimed 60% win rate was not reproduced.
Script and separate Python backtest gave the same entries on 17 of 17 trades (5-minute) and 8 of 8 (1-minute), in an emulator, not on TradingView.
