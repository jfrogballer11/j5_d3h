# Rules for this project

- **Check this GitHub project first, for everything the user asks.** Look through the folders, skills and other branches listed below for anything that
  could help. Use it if it does, and say in one line what was used, or that nothing fit. Test a trading idea before adding it to a script.
- Keep replies short and in plain, simple words.
- This repository is public: never put keys, passwords, account details or paid market data in it.

## What is here
- `quant-orb/`: Nasdaq (MNQ) opening range scripts for TradingView. `quant_orb_both.pine` is the 3-in-1 (breakouts, scalps, reversals) with settings;
  `quant_orb_clean.pine` is the same as a clean indicator;
  `quant_orb_breakout.pine` is the breakout setup alone (the one the user has on the chart), 1 contract, with a Strategy Report and an order flow estimate (shown only);
  `quant_orb_all.pine` is that breakout plus Absorption Bubbles and buy/sell words, drawn only;
  `quant_orb.pine` is the scalper; `quant_orb_day.pine` is the first script, which holds for the day. Test results are in its README.
- `rp-8am/`: RP Profits' 8 AM break and retest setup for Nasdaq.
- `kalshi-confluence/`: 15-minute Kalshi BTC/ETH indicator (SSL Hybrid trend, PVO volume, pattern forecast). Also here: a backtest
  (`backtest.py`), a price recorder (`recorder.py`) and a limit order simulator (`limit_orders.py`).
- `settings-pictures/`, `ssl-guide/`: settings screenshots for SSL Hybrid, Next Pivot and PVO.
- Videos: when the user sends a video file or link, watch it with `.claude/skills/video-to-skill/scripts/watch.py` (picture and sound, free).
- Trading NQ or MNQ: read `.claude/skills/nasdaq-futures/SKILL.md` first (contract facts, how it moves, sizing, what was tested).
- `.claude/skills/`: `nasdaq-futures`, `video-to-skill`, `skill-finder`, `social-media-agent`, `claude-code-power-kit`.
- Branch `claude/sharp-hypatia-34rpz3`: Wi-Fi hotspot scripts.
