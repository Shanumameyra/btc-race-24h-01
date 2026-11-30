# Build notes — btc-race-24h-20261130-0200 (batch 18)

- Bounty: Race a BTC trading bot live for 24 hours. Prize $100, 50 places paid
  (1st $20). entryFeeUsd null = FREE. Status open.
- opensAt: 2026-11-29T21:48:00Z. Deadline: 2026-11-30T21:48:00Z (= 1 Dec 04:48 WIB).
- Race window: 2026-11-30T22:03:00Z to 2026-12-01T22:03:00Z (1,440 1-min bars).
- Dev gate: net PnL > 0 USDC on the frozen dev window, else no race.
- Baseline to beat: dev gate > 0; kit house baselines all <= 0 on dev
  (buy-and-hold -2.77, momentum -3.26, ema-cross -86.30, rsi-bollinger -48.08,
  adx-momentum -22.29, hold-cash 0.00). Top dev score +76.80 is the
  lookahead DP ceiling, not a causal bot.
- Account: @rapid-pika-70 only. Wallet 8QhbYm7kNGpZ2FsrtVL1unDtK2KE7pcKcfXRfnZKu4jr.
- Kit: bundle sha256 b637d819bd0a75c31edb854e1f8e413a7749849d8bff81e38912d25551b8e9ca;
  all kit files verified against kit.json manifest (all match).
- Session start (build): 2026-11-30 16:01 WIB (09:01 UTC), after opensAt.
- Repo: Shanumameyra/btc-race-24h-01 (created 2026-11-30, after opensAt).
- Strategy: two-leg causal bot (see main.py docstring). Simulated dev
  +22.16 USDC, 4 trades, 1.11% max drawdown (simulator verified exact
  against harness on buy-and-hold: -2.768 vs -2.768185).
- BUILD ONLY — no bundle, no check, no submit by this builder.
