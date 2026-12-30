---
name: nasdaq-futures
description: Facts, measured price behavior, position sizing and tested results for trading Nasdaq futures (NQ and MNQ). Use for any question about NQ, MNQ, Nasdaq futures, contract size, margin, trading hours, rollover, news times, gaps, opening range, how many contracts to trade, prop firm limits, whether a Nasdaq setup or video works, or before changing any script in quant-orb/ or rp-8am/.
---

# Nasdaq futures: NQ and MNQ

Times are **Central** unless marked. The user has no trading account yet: teach simply, point to fake-money practice, never promise profit.
Facts checked December 30, 2026. **Look up again before quoting:** margins, fees, news dates, holiday hours, prop firm rules.

## The contracts
| | MNQ (micro) | NQ (mini) |
|---|---|---|
| 1 point | $2 | $20 |
| Smallest move, 0.25 point | $0.50 | $5 |
| 100 points | $200 | $2,000 |

- Same price, same chart, same signals. NQ is 10 times the money. 1 NQ = 10 MNQ.
- **Hours:** Sunday 5:00 pm to Friday 4:00 pm, closed 4:00-5:00 pm each day. Stock market session: 8:30 am-3:00 pm. Holidays are shorter.
- **Contract months:** March (H), June (M), September (U), December (Z), ending the third Friday. Traders move to the next one the Monday before.
  By that rule: March 15 and June 14, 2027 (June 18 may be a market holiday, so check CME). `MNQ1!` on TradingView switches by itself and can show a jump.
- **Margin** (money held per contract): to hold past the close, about $4,100-$4,400 for MNQ and ten times that for NQ (fall 2026). Day-trading margin
  is set by the broker, about $100-$170 for MNQ. Low margin is not low risk: the loss is points x $2, whatever the margin is.
- **Price limits:** 7% either way overnight. In the day session trading halts if the S&P 500 falls 7%, 13% or 20%.
- **US tax:** normally split 60% long-term, 40% short-term, even for day trades (Section 1256). Prop firm payouts usually are not. Ask a tax person.
- The old $25,000 day-trader minimum was a stock-account rule, and FINRA replaced it in 2026. It is not what limits futures; the broker's margin is.

## How it really moves (measured, not opinion)
From CME 1-minute prices, full stock-session days only: 1,899 MNQ days (May 2019-Dec 2026) and 2,217 NQ days (June 2010-Apr 2019).

| | MNQ 2019-26 | NQ 2010-19 |
|---|---|---|
| Usual day range (8:30-3:00) | 1.37% | 1.05% |
| First 15 minutes as a share of the day's range | 36% | 35% |
| Day closes above its open | 54% | 54% |
| **Both** sides of the first 15 minutes get broken | **52%** | **54%** |
| Overnight high or low gets broken in the day session | 95% | 97% |
| Yesterday's high broken / low broken | 55% / 44% | 56% / 43% |
| Gap under 0.5% closes the same day | 78% | 74% |
| Gap over 0.5% closes the same day | 36% | 38% |
| High or low of the day already made by 9:00 / 9:30 / 10:30 am | 62 / 79 / 91% | 59 / 77 / 91% |

- **2026 is much bigger in points:** the usual day is 387 points ($774 per MNQ, $7,740 per NQ), one day in ten is over 675. The first 15 minutes
  is about 147 points ($294 per MNQ). In 2019 a usual day was 75 points. Think in percent; old fixed-point stops do not carry over.
- **Fastest:** 8:30-9:00 am, then each half hour is quieter until about 2:30 pm. 8:30-10:00 has about 41% of the stock-session volume.
  The 7:30 and 9:00 am news minutes, 5:00 pm reopen and 2:50 pm also jump. Slowest: 11:00 am-2:30 pm.
- **What it means:** a first breakout fails to the other side about half the time, so a breakout alone is a coin flip. Most days take an overnight
  level, so "it swept the overnight high" is normal and not a signal by itself. Bias from the open is weak (54%).
- These describe the past. None is a trade by itself: anything built on one must be tested with fees.

## News that moves it
- **7:30 am:** inflation (CPI), jobs report (usually a Friday), retail sales, GDP. **9:00 am:** ISM and others.
- **1:00 pm:** Fed decision, with the press conference at 1:30.
- Big tech earnings come after 3:00 pm and move it overnight. A few huge companies are a large part of the index.
- Next, from calendar sites, so confirm at bls.gov and federalreserve.gov: jobs January 8, CPI January 13, Fed January 27, 2027.
- Orders can fill far from the stop around news. Beginner rule: no new trade 5 minutes before to 5 minutes after.

## Size and risk
`contracts = dollars you will risk / (stop in points x 2)` for MNQ, `x 20` for NQ. Round **down**; if it is under 1, skip the trade.
- Example: $200 risk, 60-point stop: 200 / 120 = 1 MNQ. The same stop on 1 NQ risks $1,200.
- Cost of one MNQ round trip in our tests: $1.24 fees + $1 slippage = about $2.24, or 1.1 points. Tiny targets are eaten by this.
- Break-even win rate before costs = 1 / (1 + reward:risk). 1:1 needs 50%, 2:1 needs 33%, 0.2:1 needs 83%.
- Starting limits to suggest: risk 0.5-1% of the account per trade, stop for the day after 2-3 losses, use MNQ and not NQ.
- Prop firms: the loss limit is the real account size. A "$50,000" account with a $2,000 limit is a $2,000 account.

## Order basics
Market = fills now, price may slip. Limit = your price or better, may not fill. Stop = becomes a market order at your price, so it can slip.
Bracket (OCO) = stop and target placed together, one cancels the other. Always send the stop with the entry.

## What we tested here (details in `quant-orb/README.md` and `rp-8am/README.md`)
| Idea | Result on real prices |
|---|---|
| 3-in-1 with the opening direction rule, 1 MNQ | 2019-26: +$43,812, 50% win. NQ prices 2010-19: +$1,868, about break-even |
| Breakout, hold for the day | Strongest of the three |
| Scalp | Weaker; faster 1 and 5-minute versions mostly failed |
| Reversal | Weakest evidence, lost 2010-19 |
| 85% win rate by tiny targets | One loss takes more than four wins; lost in the older years |
| RP Profits 8 AM | -$4,244 on 1 and 5-minute charts, 28% win |
| Trader Kane 50% model | 54 of 55 versions lost |
| Sweep and inverse (sweep + inverted fair value gap) | 80 versions, none made money in both periods; 1-minute only, not 30-second |
| Limit order entries, pattern forecast | Not better |

The good years are mostly 2019-26. Say so: there is no proven edge in the older years, and picked settings always look better than the future.

## Judging a new setup or video
1. Write exact rules: time, entry, stop, target, last exit. If it cannot be written down, it cannot be tested.
2. Test on real prices with fees and slippage, and fill limits only when price trades through.
3. Pick settings on one period, check on another. Count how many versions were tried.
4. Look at the worst drop and losing streaks, not only win rate. Fewer than 100 trades proves little.
5. Practice with fake money for weeks before real money.

Reality check to share honestly: in a study of new day traders in Brazil's index futures, 97% of those who kept at it more than 300 days lost money.

## Common beginner mistakes
Trading NQ size with an MNQ account, moving the stop, revenge trades after a loss, trading the slow middle of the day, holding past 4:00 pm by accident,
trading the old contract in rollover week, trusting a screenshot of a few winning days.

## Sources
CME: [MNQ specs](https://www.cmegroup.com/markets/equities/nasdaq/micro-e-mini-nasdaq-100.contractSpecs.html),
[price limits](https://www.cmegroup.com/education/articles-and-reports/understanding-price-limits-and-circuit-breakers),
[roll dates](https://www.cmegroup.com/trading/equity-index/rolldates.html).
[Margins](https://goldencapitalpartners.com/futures-margin/mnq), [hours](https://www.helloweekends.com/hours/cme-futures),
[tax law](https://www.law.cornell.edu/uscode/text/26/1256), [FINRA change](https://www.finra.org/rules-guidance/notices/26-10),
[news dates](https://freedomtradingschool.com/en/fomc-cpi-nfp-dates), [day trader study](https://econpapers.repec.org/RePEc:fgv:eesptd:525).
"How it moves" was calculated from licensed Databento prices, which are not in this repository.
