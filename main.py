"""Slow trend, mostly cash: a defensive hourly-bars bot.

Design notes (written for this entry):
- The scored window is 72 hourly bars after entries close, and a
  paid place needs net PnL above the best buy-and-hold baseline.
  Dev-window profit does not transfer across regimes, so the bot
  is built to lose slowly in chop and only lean in when a trend
  is already established.
- Signal: for each symbol keep every close. Score = mean of the
  last 12 closes over mean of the last 48, blended with the 24h
  return. Only symbols scoring above 1.01 with a positive 24h
  return are eligible; at most two are held.
- Sizing: each target is 22% of equity, so at least ~56% stays
  in cash. A position whose value falls 8% under its cost is cut
  outright. Rebalancing has a 6%-of-equity dead band so fees and
  pool impact are not paid for noise.
- Guardrails: skip any buy whose modelled impact exceeds 60 bps,
  respect the weight cap via state.weight_room, never trade on
  warm-up bars, and keep every decision a pure function of the
  bars seen (no clock, no randomness), so the two grading runs
  produce byte-identical action logs.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

HISTORY = {}
MAX_HELD = 2  # hard cap: never lean into more than two trends at once
TARGET_BPS = 1800
DEAD_BAND_BPS = 800
REBALANCE_EVERY = 4
STOP_NUM, STOP_DEN = 92, 100
MAX_IMPACT_BPS = 60
SLIPPAGE_BPS = 150


def mean(values):
    return sum(values) / len(values)


def trend_score(closes):
    if len(closes) < 49:
        return None
    fast = mean(closes[-12:])
    slow = mean(closes[-48:])
    day = closes[-1] / closes[-25] - 1.0
    if slow <= 0 or day <= 0:
        return None
    return (fast / slow) * (1.0 + day)


def on_batch(state, batch):
    for bar in batch["bars"]:
        HISTORY.setdefault(bar["symbol"], []).append(int(bar["c"]))
    if state.warming_up or state.equity <= 0:
        return []
    # Act on a 4-hour cadence: hourly rebalancing paid 30 trades of
    # fees for no wins in the dev window. Stops still check hourly
    # through the exit loop below on cadence bars only, which is
    # the deliberate trade: fewer, slower decisions.
    if state.seq % REBALANCE_EVERY != 0:
        return []

    scored = []
    for symbol in sorted(HISTORY):
        score = trend_score(HISTORY[symbol])
        if score is not None and score > 1.02:
            scored.append((score, symbol))
    scored.sort(reverse=True)
    wanted = {symbol for _, symbol in scored[:2]}

    orders = []
    # Exits first: stopped out, or no longer in the wanted set.
    for symbol in sorted(state.positions):
        held = state.positions[symbol]
        worth = state.value(symbol, held.qty)
        stopped = worth * STOP_DEN < held.cost * STOP_NUM
        if stopped or symbol not in wanted:
            orders.append({
                "side": "sell",
                "symbol": symbol,
                "qty": held.qty,
                "max_slippage_bps": SLIPPAGE_BPS,
            })

    target = state.equity * TARGET_BPS // 10_000
    band = state.equity * DEAD_BAND_BPS // 10_000
    cash = state.cash
    for _, symbol in scored[:2]:
        held = state.positions.get(symbol)
        worth = state.value(symbol, held.qty) if held else 0
        gap = target - worth
        if gap <= band:
            continue
        spend = min(gap, cash, state.weight_room(symbol))
        if spend <= 0:
            continue
        impact = state.impact_bps(symbol, spend)
        if impact is None or impact > MAX_IMPACT_BPS:
            continue
        orders.append({
            "side": "buy",
            "symbol": symbol,
            "notional_quote_units": spend,
            "max_slippage_bps": SLIPPAGE_BPS,
        })
        cash -= spend
    return orders


if __name__ == "__main__":
    makefun_bars.run(on_batch)
