# Quant ORB (TradingView strategy)

An opening range breakout script, rebuilt from the @tradex_labs TikTok video that shows
"TradeX QuantORB" on Micro Nasdaq futures. The creator's code isn't public, so this is a rebuild from
what is said and shown on screen, not a copy.

## Rules

| Rule | Setting | Where it comes from |
|---|---|---|
| Opening range | 9:30-9:45 am New York, high and low | Said in the video |
| Signal | A candle **closes** outside the range and is painted gold | Said and shown |
| Entry | Open of the next candle | Shown |
| Stop | Other side of the range | Shown |
| Target | 1.25R (1.25 x the distance to the stop) | Worked out from the prices on screen |
| Breakeven | Stop moves to entry after about +1R | Stop move shown; 1R fits every trade shown, exact value not visible |
| Size | About $1,500 risk per trade on $100,000 | Worked out from the contract counts |
| End of day | Open trades closed at 4:45 pm | "EOD Close" shown; time read off the chart |
| Second trade | One trade each way per day | One such day shown |
| Second trade's stop | Far end of its signal candle | **My guess** |
| ATR and relative volume filters | At least 0.8x and 1.0x normal | Filters are named in the video; **formulas and numbers are my guess** |
| No new trades after | 3:30 pm | **My guess** |

## On the chart
- Yellow lines = opening range. Gray lines = overnight high and low (information only).
- Gold candle = breakout signal. Green box = profit zone, red box = risk zone.
- Small gray x = a breakout the filters skipped. A later candle can still trigger.

## Install
Do this once in a browser at tradingview.com (the phone app can't edit Pine scripts):
1. Open **MNQ1!** on the **15-minute** chart, with extended hours (ETH) on.
2. Open **Pine Editor**, delete what's there, and paste in `quant_orb.pine`.
3. Click **Save**, then **Add to chart**. It's then under **My scripts** in the phone app.
4. Open **Strategy Report** to see past results.

Alerts: **Create alert -> Condition: Quant ORB**, and keep **alert() function calls** on.

For other markets, set commission in the script's **Properties** tab. The default, $0.62 per contract per
side plus 1 tick of slippage, is a guess for micro futures; put in what your broker charges.

## Before you trust it
- The video's settings were picked by testing many combinations on the same history shown in the results.
  That makes past results look better than future ones are likely to be.
- The video's own results show a 51-53% win rate and a $20,134 worst drop on $100,000. Check that against your
  prop firm's loss limit before copying the position size.
- Change settings on older data only, then check them on recent data you haven't looked at. Paper trade first.
