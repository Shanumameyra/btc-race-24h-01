# btc-race-24h-01

[![make.fun bounty](https://make.fun/badge/btc-race-24h-20261130-0200.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)
[![rank](https://make.fun/badge/btc-race-24h-20261130-0200/Shanumameyra/btc-race-24h-01/rank.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)
[![reward](https://make.fun/badge/btc-race-24h-20261130-0200/Shanumameyra/btc-race-24h-01/reward.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)

Two-leg paper-trading bot for the make.fun bounty
[Race a BTC trading bot live for 24 hours](https://make.fun/bounty/btc-race-24h-20261130-0200):
it trades Coinbase Wrapped BTC (cbBTC) against USDC, minute by minute,
with $1,000 of paper money. Nothing is traded for real.

## Strategy

Causal only — every decision uses bars already closed. A full-size
round trip costs roughly 26–45 bps in fee, slippage and pool impact,
so fast signals churn themselves to death on this window (the kit
baselines score −$86, −$48 and −$22 on dev). This bot waits for moves
bigger than that cost, and otherwise sits in cash:

- **Momentum rider.** Buy full size when the close is more than 1.0%
  above the close 120 bars (2 hours) earlier. Exit when that 120-bar
  return falls below −0.4%, or the position is 1.5% under its cost.
- **Dip buyer.** Buy full size when the close is more than 1.2% below
  its 60-bar moving average. Exit on +0.5% over cost, or −1.0% under it.
- One position at a time, at most one order per reply, slippage capped
  at 100 bps. No new buys in the last 60 bars of the window.

## Results (kit `grade-local`, dev window)

| bot | net PnL (USDC) | trades | max drawdown |
| --- | --- | --- | --- |
| **btc-race-24h-01** | **+22.16** | 4 | 1.11% |
| buy-and-hold | −2.77 | 1 | 2.78% |
| momentum | −3.26 | 1 | 2.78% |
| ema-cross | −86.30 | 58 | 9.09% |
| rsi-bollinger | −48.08 | 19 | 4.81% |
| adx-momentum | −22.29 | 26 | 2.53% |
| hold-cash | 0.00 | 0 | 0% |

The dev window's top score (+$76.80) is the lookahead
dynamic-programming ceiling, not a causal bot; this entry is causal
and passes the dev gate (net PnL above $0) with a wide margin.

## Run

The grader runs `python3 -P -s /bot/main.py` (Python 3.13, standard
library only). `vendor/makefun_bars.py` is a byte-identical copy of the
kit's `sdk/makefun_bars.py`. Local grade:

```
node cli/makefun.mjs grade-local --kit <kit-dir> --bot . --driver process
```

## Files

- `main.py` — the bot (entrypoint)
- `vendor/makefun_bars.py` — kit SDK shim, byte-identical copy
- `.makefun/owner.json` — claim file (wallet)
- `LICENSE` — MIT
