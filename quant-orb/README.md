# Quant ORB Scalper for Micro Nasdaq (TradingView strategy)

A scalping script for **MNQ1!** on 1, 5 or 15-minute charts, built on the opening range breakout in the @tradex_labs TikTok video
("TradeX QuantORB"). It is a rebuild from what the video says and shows, not the creator's code, and the scalp rules are our own.
There are no settings: the rules are fixed near the top of `quant_orb.pine`.

## Rules

| Rule | Value | Where it comes from |
|---|---|---|
| Opening range | 9:30-9:45 am New York, high and low | Said in the video |
| Signal | A 15-minute candle **closes** outside the range and is painted yellow | Said and shown |
| Entry | Open of the next candle | Shown |
| Stop | Far end of the yellow candle | Added for scalping; the video uses the other side of the range |
| Target | 1.25R (1.25 x the distance to the stop) | Worked out from the video |
| Breakeven | Stop moves to entry after +1R | Move shown; exact value is a guess |
| Longest trade | 60 minutes | Added for scalping |
| No new trades after | 11:30 am | Added for scalping |
| Trades per day | One each way at most | Shown |
| Size | $500 risk, skipped if one contract risks more; position value at most 10x the account | Chosen here |
| ATR filter | Skip when daily ATR is under 0.8x its 50-day average | Filter named in the video; formula and number are a guess |
| Momentum filter | Breakout must be outside the normal move for that time of day (14 days) | Idea from the paper in the second video |

On the chart: yellow candle = breakout signal, green box = profit zone, red box = risk zone, dark lines = overnight high and low.
Each trade has a LONG or SHORT tag, a green and red position box, colored Entry, Stop and Take profit prices, and an EXIT tag with the result. The box at the top right says what to
do now and when the last signal was. Times shown on the chart are Central; the rules run on New York time.

**Results further down marked "Hold for the day", and all older tests, came from the hold-for-the-day script,
`quant_orb_day.pine`**, or earlier versions of it. It used the other side of the range as the stop and held until the target, the stop or 4:45 pm.

## Install
Do this once in a browser at tradingview.com (the phone app can't edit Pine scripts):
1. Open **MNQ1!** (Micro Nasdaq) or **NQ1!** (E-mini Nasdaq) on any chart from **1 minute to 1 hour**, with extended hours (ETH) on.
2. Open **Pine Editor**, delete what's there, and paste in `quant_orb.pine`.
3. Click **Save**, then **Add to chart**. It's then under **My scripts** in the phone app.
4. Open **Strategy Report** to see past results.

Alerts: **Create alert -> Condition: Quant ORB**, and keep **alert() function calls** on.

For other markets, set commission in the script's **Properties** tab. The default, $0.62 per contract per
side plus 1 tick of slippage, is a guess for micro futures; put in what your broker charges.

## Nasdaq futures: MNQ and NQ
Both follow the same price, so the signals are nearly identical. NQ is 10 times bigger: $20 a point instead of $2.

Oct 19 - Dec 29, 2026, 15-minute chart, momentum filter (ATR filter had too little history):

| Market and settings | Account | Trades | Win rate | Net | Worst drop | Worst trade |
|---|---|---|---|---|---|---|
| MNQ (micro), $0.62 commission | $100,000 | 39 | 54% | +$5,314 | $5,239 | -$1,530 |
| NQ (mini), $2.25 commission | $100,000 | 39 | 54% | +$32,315 | $16,778 | -$6,370 |

- These two rows used $1,500 risk and "Trade 1 contract anyway". The script now uses $500 and skips the trade, so NQ takes almost
  no trades unless you raise the risk (one contract risked about $3,900 on a typical day).
- Results elsewhere in this file used "Skip the trade" unless they say otherwise.
- On NQ, set commission in the Properties tab to what your broker charges.

## Timeframes
Works on any chart from 1 minute to 1 hour. By default the signals come from 15-minute candles on every chart.
**1, 3, 5 and 15 minute** give the same trades. On **2, 10, 30, 45 minute and 1 hour** the script can only check when that chart's
candle closes, so some signals come later or are missed.

Nasdaq, Jan 2005 - May 2020, momentum + ATR filters:

| Chart | Signals from | Net | 2005-2012 | 2013-2020 |
|---|---|---|---|---|
| 1 minute | 15-minute candles | +$62,440 | -$18,203 | +$80,643 |
| 3 minute | 15-minute candles | +$72,723 | -$8,635 | +$81,357 |
| 5 minute | 15-minute candles | +$68,356 | -$10,229 | +$78,584 |
| 15 minute | 15-minute candles | +$67,813 | -$9,223 | +$77,037 |
| 30 minute | chart close | +$41,753 | -$11,745 | +$53,499 |
| 1 hour | chart close | +$45,492 | -$10,548 | +$56,040 |
| 1 minute | its own candles | -$70,090 | -$167,167 | +$97,077 |
| 3 minute | its own candles | -$36,854 | -$96,645 | +$59,791 |
| 5 minute | its own candles | +$38,395 | -$67,059 | +$105,454 |

The earlier version could switch to the chart's own candles. The small gaps between the first four rows come from seeing price
moves inside each candle in more detail. Lower charts load fewer days of history on TradingView.

## Scalping results (this script)

Same 15-minute breakout signal and filters, but the stop is the far end of the breakout candle, a trade lasts 60 minutes at most, and no
new trades start after 11:30. "Hold for the day" is the earlier version with the original rules. The results elsewhere in this file are for
"Hold for the day".

MNQ, May 2019 - Dec 2026, real 1-minute prices, $500 risk, fees and 1 tick slippage:

| Style | Trades | Win rate | Net | Profit factor | Worst drop |
|---|---|---|---|---|---|
| Scalp | 861 | 50% | +$24,305 | 1.18 | $10,268 |
| Hold for the day | 984 | 55% | +$38,694 | 1.32 | $2,715 |

- Scalp by year: 2019 +$4,970, 2020 +$822, 2021 +$7,857, 2022 +$2,641, 2023 -$5,039, 2024 +$5,215, 2025 +$4,442, 2026 +$3,397.
- Settings were picked on 2019-2022 (+$16,290); 2023-2026 was unseen (+$8,014, profit factor 1.12), which is weak enough to be luck.
- 1, 3, 5 and 15-minute charts gave the same 31 entries from Oct 20 to Dec 28, 2026. Exits can differ slightly, because small candles show
  the order of prices better. The momentum average always comes from 15-minute candles, so a 1-minute chart with little history still filters.
- Faster versions failed: of 216 tests using 1 and 5-minute signals, 25 made money in both periods.
- The script in a Pine emulator took the same 112 trades as this test from Jan 23 to Dec 28, 2026 (+$4,254 against +$4,264).

## Nasdaq futures, full history (real CME prices)

1-minute NQ and MNQ prices from Databento (front contract by volume, not back-adjusted), $1,500 risk and "Trade 1 contract anyway" (the script now uses $500 and skips the trade), 1 tick
slippage. Fees per side: $0.62 on MNQ, $2.25 on NQ. The prices are licensed, so they are not in this repository.

| Year | NQ (mini) | MNQ (micro) |
|---|---|---|
| 2010 (from June) | -$27,274 | |
| 2011 | +$9,633 | |
| 2012 | +$23,452 | |
| 2013 | -$2,089 | |
| 2014 | -$4,768 | |
| 2015 | +$1,300 | |
| 2016 | -$3,154 | |
| 2017 | +$15,025 | |
| 2018 | +$20,468 | |
| 2019 | +$23,824 | +$19,472 (from May) |
| 2020 | +$11,934 | +$19,280 |
| 2021 | +$17,374 | +$13,308 |
| 2022 | +$48,655 | +$11,585 |
| 2023 | +$29,392 | +$10,227 |
| 2024 | +$48,780 | +$35,325 |
| 2025 | +$17,418 | +$11,792 |
| 2026 | +$66,188 | +$17,106 |
| **Total** | **+$296,158** | **+$138,095** |
| Trades / win rate | 2,341 / 51% | 1,122 / 54% |
| Profit factor | 1.19 | 1.30 |
| Worst drop | $42,330 | $10,371 |

- MNQ, June 2020 to January 2024, which no setting was chosen on: 586 trades, 54% win, +$49,568, profit factor 1.19.
- Hold for the day, MNQ with $500 risk and "Skip the trade": 984 trades, +$38,694, worst drop $2,715.
- Recent NQ results are inflated in size, because one mini often risks more than $1,500.
- The script itself, run in a Pine emulator on 2026 MNQ prices, matched this test on all 150 trades.
- TradingView's own report for Jun 30 - Dec 30, 2026 showed 70 trades, 50% win, +$5,725. Starting this test cold on the same dates gives
  69 to 71 trades, 51% win and +$4,262 to +$5,015. With earlier history loaded, the momentum filter is active from day one and it is 60 trades, +$8,841.

## Nasdaq results (current default: momentum + ATR filters)
$1,500 risk per trade on $100,000.

| Test | Trades | Win rate | Net | Worst drop |
|---|---|---|---|---|
| 2005-2012, index prices | 1,341 | 45% | -$11,012 | $55,904 |
| 2013 - May 2020, index prices | 970 | 50% | +$79,346 | $16,827 |
| Feb 2024 - Dec 2026, QQQ hourly, 9:30-10:30 range, no fees | 262 | 58% | +$21,054 | $7,175 |
| Oct 19 - Dec 29, 2026, MNQ, fees included (ATR filter had no data yet) | 38 | 53% | +$4,717 | $5,239 |

- On these index prices, with fees scaled to the price level, every year from 2011 to 2020 was positive. On real futures prices with real fees, 2013, 2014 and 2016 were small losers (see the futures test above).
- These rows skip June 2020 to January 2024; the futures test above covers it.
- Turning the volume filter off was decided from the 2005-2020 results above, so those rows flatter it slightly.
- The longest losing streak was 16 trades in a row.
- One MNQ contract recently risked about $390 on a typical day and up to $1,390.
- The index tests use today's fees scaled to the old prices. They ran in a backtester that matched the script in a Pine emulator,
  not on TradingView.

## S&P 500
| Symbol | Point value | Notes |
|---|---|---|
| MES1! | $5 | Best fit: contracts are small enough to size properly |
| ES1! | $50 | One contract often risks more than $1,500, so many days are skipped |
| SPY | $1 a share | Lower `maxLev` in the script to 1-4, and set commission to your broker's |

Results in a Pine emulator (not TradingView), Oct 19 - Dec 29, 2026, $100,000 account, $1,500 risk, fees included:

| Market | Filters | Trades | Win rate | Net | Worst drop |
|---|---|---|---|---|---|
| MES | On | 50 | 38% | -$7,104 | $11,489 |
| MES | Off | 66 | 41% | +$1,521 | $9,155 |
| MNQ | On | 43 | 51% | +$6,119 | $3,365 |
| MNQ | Off | 61 | 49% | +$4,646 | $7,709 |

"On" means the volume filter only: there was too little history for the ATR filter to switch on.
These samples are too small to prove anything either way.

### 15-year test, exact 9:30-9:45 rules
S&P 500 and Nasdaq index prices (Oanda, 15-minute candles built from 1-minute data), Jan 2005 - May 2020. $1,500 risk per trade,
position cap based on a fixed $100,000. Fees and slippage are today's micro-futures costs, scaled to the index price at the time.

| S&P 500 | Trades | Win rate | Net | 2005-2012 | 2013-2020 |
|---|---|---|---|---|---|
| No filters | 5,347 | 43% | -$191,206 | -$71,873 | -$119,333 |
| Volume + ATR (old default) | 3,492 | 43% | -$170,489 | -$107,090 | -$63,399 |
| Momentum only | 2,684 | 46% | -$70,749 | -$33,020 | -$37,730 |
| Momentum + volume + ATR (second-video version) | 1,844 | 46% | -$32,056 | -$13,159 | -$18,897 |
| Momentum only, longs only | 1,338 | 50% | +$31,917 | +$19,084 | +$12,833 |

| Nasdaq | Trades | Win rate | Net | 2005-2012 | 2013-2020 |
|---|---|---|---|---|---|
| Volume + ATR (old default) | 3,437 | 43% | -$63,591 | -$66,108 | +$2,517 |
| Momentum only | 2,598 | 47% | +$54,509 | -$25,609 | +$80,118 |
| Momentum + volume + ATR (second-video version) | 1,836 | 47% | +$10,170 | -$32,785 | +$42,955 |

- Losses are larger than $100,000 because the test keeps trading at full size; a real account would have stopped.
- With fixed, unscaled fees the results are worse: every version tested lost the whole account.
- The profitable rows are not strong enough to rule out luck, and longs-only was one of ten versions tried in a market that mostly rose.
- The other S&P results in this file were run before the momentum filter was added.

### Longer S&P test (approximate)
SPY, hourly candles, Feb 2024 - Dec 2026, $100,000 account, $1,500 risk, size cap 4x, **no commission**.
Hourly data can't show 9:30-9:45, so this uses a **9:30-10:30 range**. It is a cousin of the script's default, not the same test.

| Filters | Trades | Win rate | Net | Worst drop | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| On | 337 | 48% | +$1,314 | $16,801 | -$11,187 | +$19,071 | -$6,569 |
| Off | 664 | 47% | +$8,737 | $16,329 | +$2,857 | +$14,742 | -$8,862 |

SPY itself rose about 51% over the same period.

### Full history on TradingView
Open MES1! or ES1! on the 15-minute chart with the script added, then **Strategy Report -> date range -> Entire history**.
That uses Deep Backtesting, which needs a paid TradingView plan. ES1! goes back further than MES1!, which started in 2019;
on ES1!, raise "Risk per trade" (for example to $15,000 with a $1,000,000 account) or most days are skipped.

## Before you trust it
- The video's settings were picked by testing many combinations on the same history shown in the results.
  That makes past results look better than future ones are likely to be.
- The video's own results show a 51-53% win rate and a $20,134 worst drop on $100,000. Check that against your
  prop firm's loss limit before copying the position size.
- Change settings on older data only, then check them on recent data you haven't looked at. Paper trade first.

## Breakout only (`quant_orb_breakout.pine`)
One setup and nothing else: 8:30-8:45 am Central range, trades only the way the day opened, 15-minute close outside the range, stop at the other side,
take profit 1.25x the risk, stop to entry after 1x, no new trades after 2:30 pm, out by 3:45 pm. 1 contract, skipped if it risks more than $500.

| 1 contract, fees and slippage included | Trades | Win rate | Result | Worst drop |
|---|---|---|---|---|
| MNQ May 2019-Dec 2026, out by 3:45 pm (what the script does) | 690 | 58% | +$24,911 | $1,810 |
| MNQ May 2019-Dec 2026, out by 3:00 pm | 690 | 58% | +$24,485 | $1,428 |
| NQ Jun 2010-Apr 2019, out by 3:45 pm, at $2 a point | 806 | 50% | +$3,320 | $689 |
| NQ Jun 2010-Apr 2019, out by 3:00 pm, at $2 a point | 806 | 50% | +$3,091 | $685 |

**Correction:** the long tests in the sections below closed breakouts at 3:00 pm Central, but the scripts hold them until 3:45 pm. For all three setups together
the difference is small: +$44,017 instead of +$43,592 (MNQ) and +$2,010 instead of +$1,781 (NQ).

TradingView's own compiler accepts this script, the 3-in-1 and the indicator with no errors (Jan 2, 2027). On Dec 29-31, 2026, days that were not in any test, it took
one trade: short on Dec 31 at 9:30 am Central, 27559.25 to 27273.25, +$571.

Seen running on a real TradingView chart (MNQ1!, 15-minute, Jan 2, 2027): it took that same Dec 31 short, with the exit on the 11:30 candle.
**No yellow candle?** Another indicator can paint over it. "Absorption Bubbles" (profitprotrading) recolors high-volume candles pink, rgb(255, 132, 132).
Hide it, or switch off its candle colors in its Style settings.

Trades checked in an emulator: same trades as the 3-in-1 with only breakouts on (67 of 67 on 15-minute, 10 of 10 on 5-minute, same on 1-minute),
and the same 56 entries as the long test from Feb 20 to Dec 2026.

## All in one (`quant_orb_all.pine`)
The QORB Breakout trades plus two other indicators from the user's chart, drawn in the same script so nothing covers the yellow candle:
"Absorption Bubbles" (profitprotrading, MPL 2.0) and the buy and sell words of "SMA 9/50/180 | EMA 20 | BUY/SELL" (mphillipsvzw). Average lines and busy-candle colors are off.
Same 11 trades as the breakout script on 1, 5 and 15-minute charts (Nov 24-Dec 31, 2026). All 770 bubbles and 277 words match the originals. TradingView's compiler: no errors.

**Tested as trade filters, not used** (MNQ 2019-26 / NQ 2010-19, breakout alone: +$24,911 / +$3,320):

| Only trade when it agrees | MNQ | NQ |
|---|---|---|
| Price vs SMA 50 | +$23,672 | +$3,169 |
| Price vs SMA 180 | +$22,766 | +$2,750 |
| SMA 9 vs SMA 50 | +$21,995 | +$3,745 |
| Buy/sell side | +$25,495 | +$3,376 |
| Bubble in the signal candle | +$9,243 | +$2,228 |
| Pink or green busy candle | +$18,790 | +$3,671 |

The buy/sell side skips almost nothing (684 of 690 trades left), so its small gain is noise. Trading the buy and sell words alone, 15-minute, day session: +$246 (5,363 trades) and -$9,721 (6,271).

## Opening direction rule (3-in-1 and clean version)
Breakouts and scalps only trade the way the day opened against yesterday's close (4 pm New York). Found by testing 10 other exits and 20 filters on
MNQ, then checked on NQ from 2010 to April 2019, which was not used to find it. 1 contract each at $2 a point, fees and slippage included:

| | Trades | Win rate | Result | Worst drop |
|---|---|---|---|---|
| MNQ May 2019-Dec 2026, before | 2,470 | 50% | +$40,654 | $2,275 |
| MNQ May 2019-Dec 2026, with the rule | 2,069 | 50% | +$43,812 | $2,166 |
| NQ Jun 2010-Apr 2019, before | 2,777 | 43% | -$2,556 | $2,758 |
| NQ Jun 2010-Apr 2019, with the rule | 2,206 | 44% | +$1,868 | $1,005 |

Before 2019 the whole script barely broke even, and reversals lost money (-$1,509 with the rule). Letting reversals run to 3x until the close made
that worse (-$3,155), so its better 2019-2026 result may not last. The tables below are from before this rule.

### Why 2010-2019 only broke even
1 contract at $2 a point, with the opening direction rule; a limit only fills when price trades through it. Costs are $1.24 in fees plus slippage, slightly rounded.

| | Before costs | Costs | After costs |
|---|---|---|---|
| All three, NQ 2010-19 | +$6,234 | $4,453 | +$1,781 |
| All three, MNQ 2019-26 | +$47,707 | $4,115 | +$43,592 |
| Breakout only, NQ 2010-19 (806 trades, 50% win) | +$4,693 | $1,602 | +$3,091 |
| Breakout only, MNQ 2019-26 (690 trades, 58% win) | +$25,832 | $1,346 | +$24,485 |

- **Smaller market:** the usual price was about 4,100 against 15,100, so the same percentage move paid about a quarter as much while costs stayed the same.
- **Weaker signal:** breakouts made 0.07% of the price per trade before costs, against 0.12% later.
- **Reversals** made almost nothing before costs and lost $1,548 after them. Breakouts made most of their old profit in 2018 (+$2,022).

### 1-hour high and low, tested and not added
Breakout setup only, same filters and exits, 1 contract, at most $500 risk, fees and slippage included. Times are Central.

| High and low used | MNQ 2019-26: trades / win / net | NQ 2010-19: trades / win / net |
|---|---|---|
| 8:30-8:45 (now) | 690 / 58% / +$24,485 | 806 / 50% / +$3,091 |
| 8:30-9:00 | 610 / 60% / +$19,542 | 736 / 51% / +$2,869 |
| 8:30-9:30 | 477 / 60% / +$10,356 | 638 / 53% / +$2,445 |
| Last finished hour (from 8:30) | 596 / 58% / +$11,849 | 659 / 52% / +$2,123 |
| Hour before the open, 7:30-8:30 | 768 / 55% / +$22,232 | 885 / 48% / +$1,369 |
| Now, and the close must also clear the 7:30-8:30 high or low | 678 / 59% / +$24,614 | 799 / 51% / +$3,272 |

The last row is slightly better in both periods, but it only removes about 1% of trades, too few to mean anything. Other stops and targets on the 1-hour
range did not beat the current setup.

### Order flow, tested: shown in `quant_orb_breakout.pine`, not used to pick trades
Real order flow (who hit the bid, who paid the ask) needs paid tick data and was not tested. This is an estimate: each 1-minute candle's volume counts as buying
if it closed up and selling if it closed down. Breakout setup only, out by 3:45 pm Central, 1 contract, costs included. "Agrees" = more buying for a long, more selling for a short.

| Only take a breakout when | MNQ 2019-26: trades / win / net | NQ 2010-19: trades / win / net |
|---|---|---|
| No order flow rule (now) | 690 / 58% / +$24,911 | 806 / 50% / +$3,320 |
| The yellow candle agrees | 680 / 57% / +$23,579 | 795 / 51% / +$3,238 |
| The yellow candle agrees, at least 60% | 622 / 58% / +$20,288 | 744 / 51% / +$3,322 |
| The whole day so far agrees | 679 / 57% / +$22,305 | 784 / 51% / +$3,197 |
| Order flow is at a new high for the day too | 625 / 57% / +$22,131 | 736 / 51% / +$3,473 |

About 93% of the breakouts we already take have order flow on their side, and the ones that did not were no worse. A second way to estimate it (where each candle closed in
its range) gave +$26,352 / +$3,220 at best: better in one period, worse in the other. 17 versions tried, none clearly better in both, so the switch is off by default.

### "Pro Scalper" scripts from TradingView's search, tested and not added
Six open-source community scripts, run with their own code and default settings in an emulator on 5-minute bars, 1 contract, $2.24 a round trip.
The sample is every third block of about 9 weeks: 14 blocks of MNQ (2019-2026) and 16 of NQ (2010-2019, counted at $2 a point).

| Script | MNQ trades, wins | MNQ 2019-26 | NQ 2010-19 |
|---|---|---|---|
| QORB Breakout (ours, same weeks) | 265, 58% | **+$9,543** | **+$585** |
| Fabio Valentini Pro Scalper (PickMyTrade) | 1158, 59% | +$8,362 | -$1,117 |
| ORB Pro (blitz_algo) | 215, 41% | -$2,913 | +$425 |
| Pro Scalper v9.0 (heriniaina2022) | 1566, 35% | -$4,475 | -$8,413 |
| Pro Scalper AI (BullByte) | 830, 48% | -$6,708 | +$73 |
| Pro Scalper: Kalman (Quantum-Edge-Capital) | 1720, 40% | -$12,227 | -$703 |
| NQ Phantom Scalper Pro (TradeManager_PRO) | 3433, 24% | -$22,503 | -$12,940 |

- Fabio over all the data: MNQ +$8,377, NQ -$4,278. Its moving stop flatters it on 5-minute bars: with exits replayed on 1-minute bars (worst case inside each minute)
  it is **-$5,927 on MNQ and -$7,883 on NQ**. It also starts at 9:30 Central on MNQ because its session has no time zone. Starting at 8:30 did worse.
- ORB Pro can never short: `doShort = shortCondition and not tradesLeft`, while `shortCondition` needs `tradesLeft`.
- BullByte and Kalman are indicators with no exits, so these rules are ours: trade each Strong or B/S signal from 8:30 am, reverse on the opposite one, flat at 3:40 pm Central.
- v9.0 took no trades with its $10,000 account (1 MNQ is worth more than that), so it was given a larger one and 4 contracts to split, scored per contract.
- Our script was tuned on this same data, so its lead is flattered.

### Ideas from the Kalshi bot, tested here (1 contract each, with the opening direction rule)
- **Volume check:** already in use for scalps and reversals.
- **Waiting for a better price (limit orders):** worse for all three together. MNQ fell from +$43,812 to between +$8,651 and +$23,898.
- **Pattern forecast (60% of the 15 best matches agree):** scalps got worse. Reversals did better per trade but total profit fell from about $9,800
  to $5,600 on MNQ. Not added.
- **Luck check (days redrawn at random 4,000 times, 95% range):** MNQ 2019-2026 +$27,506 to +$60,452. NQ 2010-2019 -$2,190 to +$5,842, so no proven
  edge in the older years. The range does not count the many ideas tried, so it looks better than it should.
- **Bet size (quarter Kelly):** about $6,300 of account per 1 contract of each setup on 2019-2026 results, $8,700 on 2010-2019 results.

### Trader Kane's model (Chart Fanatics video HNuRp9Z1bMs), tested and not added
Rules as coded: 9:30-11:30 am New York, price sweeps the previous hour's high or low (optionally the previous 4-hour one too), a 1, 3, 5 or 15-minute
candle closes back inside with the hourly candle flipped, stop past the sweep, target 50% of the range or 2R, stop to entry at 1R or never.
- MNQ 2019-2026: 54 of 55 versions lost money, the other made $140. NQ 2010-2019: all 55 lost.
- His Nasdaq / S&P divergence (15-minute index prices, 2005-2020, only the case where the Nasdaq sweeps and the S&P does not): all lost, and
  trades with the divergence did worse than trades without it.
- As a filter on our own reversals, the sweep of the last hour or 4 hours helped in some years and hurt in others.
- Not tested: his own judgment on which setups to take, inversion gaps, recent S&P futures.

### "Sweep and inverse" (sweep + inverted fair value gap), tested and not added
Rules as coded: an untouched Asia, London or previous-day high or low, or a 30-minute swing inside a 30-minute gap, is swept. A fair value gap made on
the way there is then closed through (the inversion). Enter at the next open, stop past the sweep, target the next untouched level on the other side
(or 1x / 2x the risk), at most 2 trades a day, out by 4 pm New York.
- 80 versions (1, 2, 3 and 5-minute candles, 9:30-11:30 or until 3 pm, plus a few overnight). MNQ 2019-2026: 9 made money. NQ 2010-2019: 2 did. None did in both.
- Closest to the video (1-minute, all levels, next level as target, 9:30-11:30): MNQ 1,165 trades, 23% win, -$2,526. NQ 1,360 trades, 23% win, -$4,112.
- Even before costs, the 1:1 version on 1-minute candles was no better than a coin flip in both periods.
- Not tested: 30-second candles (our prices are 1-minute) and choosing setups by eye.

### Higher win rate, tested
Take profit made smaller, 1 contract of each setup, fees included, take profit only counts when price trades through it.

| Setup, take profit x risk | MNQ 2019-26 win / net | NQ 2010-19 win / net |
|---|---|---|
| Now: all three, 1.25 / 1.25 / 2 | 50% / +$43,592 | 44% / +$1,781 |
| Breakouts and scalps only, 1.25 | 57% / +$33,993 | 51% / +$3,330 |
| Breakouts and scalps only, 1 | 60% / +$31,399 | 54% / +$2,887 |
| Breakouts and scalps only, 0.5 | 69% / +$19,581 | 64% / +$554 |
| Breakouts and scalps only, 0.2 | 85% / +$9,278 | 80% / -$1,378 |
| All three, 0.15 | 85% / +$5,871 | 75% / -$4,231 |

At 0.2 the average MNQ win is $40 and the average loss is $175, so one loss takes back more than four wins. No version with an 85% win rate made
money in both periods. Moving the stop to the entry or not made almost no difference.

## Clean chart version (`quant_orb_clean.pine`, "QORB")
The 3-in-1 as an indicator instead of a strategy, so TradingView adds no trade arrows and there is nothing to switch off. Same rules and same trades
(347 of 347 against the strategy version on 1, 5 and 15-minute charts, in the emulator). Settings are numbers, colors and sizes; risk 0 turns a setup
off. It has no Strategy Report; use `quant_orb_both.pine` for that.
It uses the first look: yellow and orange signal candles (LONG / SHORT / REVERSAL bubbles are a setting, off by default), blue entry and red stop arrows, Take profit tags, EXIT tags and a dark info box. The plain-text look is
in the git history (commit 4196394).

## Breakouts, scalps and reversals in one script (`quant_orb_both.pine`, "Quant ORB 3-in-1")
It has the same candles, tags and info box as QORB, plus the Strategy Report. TradingView adds its own small trade arrows to any strategy; turn them
off in the script's settings, Style tab.
Each has its own position, stop and take profit. Every rule, size, line, color and text size is a setting; the defaults are what was tested.
- **Breakout** = the hold-for-the-day rules, **Scalp** = the scalper's rules (both on the yellow candle).
- **Reversal** (orange candle): price goes outside the 9:30-9:45 range, then a 15-minute candle closes back inside. Trade the other way, stop one
  tick past the furthest price, take profit 2x the risk, 60 minutes at most, none after 11:30 am New York, 1 contract.
- Scalps and reversals only trade when **volume is rising** (PVO 6/13/5 on 15-minute candles, from `kalshi-confluence/`). Can be switched off.
- A reversal is skipped while a breakout or scalp is open the other way. A new breakout closes a reversal in its way.

MNQ, May 2019 to Dec 2026, 1 contract each, fees and slippage included, worst drop by day (Python backtest):

| | Trades | Win rate | Result | Worst drop |
|---|---|---|---|---|
| Breakout | 982 | 55% | +$23,532 | $1,869 |
| Scalp | 546 | 52% | +$7,258 | $2,331 |
| Reversal | 942 | 43% | +$9,863 | $2,013 |
| All three | 2,470 | 50% | +$40,654 | $2,275 |
| All three, without the volume check | 3,202 | 48% | +$37,080 | $3,272 |

The volume check helped scalps and reversals per trade in both 2019-2022 and 2023-2026. On breakouts it cut the profit, so it is off there. The
SSL trend, 1-minute SSL direction and 1-minute PVO checks from the same indicator did not help enough to add.

Letting reversals run (take profit 3x, longest trade 0 = until the close) made $14,912 instead of $9,863, with a 33% win rate instead of 43% and a
$2,342 drop; all three together made $45,702 with a $2,687 drop. It was the best of 6 exits tried at the normal stop. A wider stop alone did not help
clearly. The defaults are unchanged; both are settings.

The reversal rule was the best of 160 versions on 2019-2022, and only 46 of the 160 made money in both 2019-2022 and 2023-2026. Its result is weak
evidence. At $500 risk per trade instead of 1 contract, reversals had a $9,826 drop, so they default to 1 contract.
Script and backtest had the same entries and sizes for 34 of 34 trades from Sept 23 to Oct 28, 2026. Emulator only, not TradingView.
