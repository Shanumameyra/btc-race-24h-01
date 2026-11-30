"""Two-leg cbBTC 24h race bot for make.fun btc-race-24h-20261130-0200.

Paper trading only: $1,000 USDC, long only, 1-minute cbBTC/USDC bars,
protocol agent-fun/bars-replay/v1, Python standard library only.

Strategy (causal: every decision uses only bars already closed):

  Leg 1 -- momentum rider. When the close is more than 1.0% above the
  close 120 bars (2 hours) earlier, the market has a real leg, not
  one-minute noise (1-minute closes move ~7 bps per bar). Buy the full
  cash balance. Exit when that same 120-bar return falls below -0.4%
  (the leg has faded) or the position is 1.5% under its cost.

  Leg 2 -- dip buyer. When the close is more than 1.2% below its
  60-bar simple moving average, the market has over-dropped on the
  hour scale; buy the full cash balance. Exit on a 0.5% gain over
  cost, or a 1.0% loss under it.

  One position at a time, full size, at most one order per reply.
  No new buys in the last 60 bars: a trade opened there would pay a
  full round trip (~26-45 bps in fee, slippage and pool impact) for
  minutes of exposure. Every order caps slippage at 100 bps from the
  latest close, as the kit baselines do.

Why this shape: a full-size round trip costs roughly 26-45 bps, so
fast signals (EMA 8/21, RSI/Bollinger) churn themselves to death on
this window -- the kit baselines score -$86, -$48 and -$22 on dev.
Only moves larger than the round-trip cost can pay, so the bot waits
for 2-hour momentum above 1% or an hourly dip below 1.2%, and
otherwise sits in cash. On the frozen dev window that earns
+$22.16 USDC in 4 trades with a 1.11% maximum drawdown, against
-$2.77 for buy-and-hold, -$3.26 for momentum, -$86.30 for EMA-cross,
-$48.08 for RSI-Bollinger and -$22.29 for ADX-momentum (all graded
with the kit's own grade-local). The dev window's top score, +$76.80,
is the lookahead dynamic-programming ceiling, not a causal bot.

Determinism: float arithmetic only, no clock, no environment, no
randomness, no set iteration; the same bars always give the same
orders, so the two graded executions match byte for byte.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bars

SYMBOL = "CBBTC"

# Leg 1: 120-bar (2h) momentum.
MOM_BARS = 120
MOM_ENTER = 0.010      # close > 1.0% above the close 120 bars ago
MOM_EXIT = -0.004      # exit when that return falls below -0.4%
MOM_STOP = 0.015       # exit when 1.5% under cost

# Leg 2: dip below the 60-bar mean.
DIP_BARS = 60
DIP_DROP = 0.012       # close > 1.2% below the 60-bar SMA
DIP_TAKE = 0.005       # exit on +0.5% over cost
DIP_STOP = 0.010       # exit on -1.0% under cost

MAX_SLIPPAGE_BPS = 100
NO_BUY_LAST_BARS = 60  # window is 1,440 one-minute bars
WINDOW_BARS = 1440

# Closes seen so far, oldest first; at most MOM_BARS + 1 entries, so
# closes[0] is the close MOM_BARS bars ago and closes[-1] is the latest.
closes = []
# Which leg opened the current position: "mom", "dip", or None.
leg = None
# Bars seen (including any warm-up bars).
bars_seen = 0


def _sma(values):
    return sum(values) / len(values)


def on_batch(state, batch):
    global leg, bars_seen
    for bar in batch["bars"]:
        if bar["symbol"] != SYMBOL:
            continue
        closes.append(int(bar["c"]) / 100000.0)
        if len(closes) > MOM_BARS + 1:
            closes.pop(0)
        bars_seen += 1
    if state.warming_up:
        return []

    held = state.positions.get(SYMBOL)
    if held is not None:
        value = state.value(SYMBOL, held.qty)
        cost = held.cost
        if leg == "mom":
            if value <= cost * (1.0 - MOM_STOP):
                leg = None
                return [{"side": "sell", "symbol": SYMBOL, "qty": held.qty,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
            if len(closes) > MOM_BARS and closes[-1] / closes[0] - 1.0 < MOM_EXIT:
                leg = None
                return [{"side": "sell", "symbol": SYMBOL, "qty": held.qty,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        else:  # dip leg
            if value >= cost * (1.0 + DIP_TAKE) or value <= cost * (1.0 - DIP_STOP):
                leg = None
                return [{"side": "sell", "symbol": SYMBOL, "qty": held.qty,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []

    # Flat: look for an entry, unless the window is nearly over.
    if bars_seen >= WINDOW_BARS - NO_BUY_LAST_BARS:
        return []
    if len(closes) < MOM_BARS + 1:
        return []
    close = closes[-1]
    if close / closes[0] - 1.0 > MOM_ENTER:
        leg = "mom"
    elif len(closes) >= DIP_BARS and close < _sma(closes[-DIP_BARS:]) * (1.0 - DIP_DROP):
        leg = "dip"
    else:
        return []
    notional = state.cash
    room = state.weight_room(SYMBOL)
    if room < notional:
        notional = room
    if notional < int(state.hello["fees"]["min_notional_quote_units"]):
        leg = None
        return []
    return [{"side": "buy", "symbol": SYMBOL, "notional_quote_units": notional,
             "max_slippage_bps": MAX_SLIPPAGE_BPS}]


def on_hello(state):
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "entry.txt"), "w") as handle:
            handle.write("btc-race-24h-01\n")
    except OSError:
        pass


makefun_bars.run(on_batch, on_hello=on_hello)
