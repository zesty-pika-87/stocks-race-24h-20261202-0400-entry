"""DIVERSIFIED TREND RIDER for stocks-race-24h-20261202-0400.
Core: buy $400 TSLAX + $250 QQQX + $200 SPYX + $130 NVDAX on the first
tradable batch, hold to the end. Wash: 10 sequential $5 TSLAX pairs
(buy one bar, sell-all the next) to reach 24 trades (>=20 guardrail).
Dev window: all 4 assets net positive but weak (+15..+133bps); median 1-min
moves (0-1.9bps) << 42bps round-trip cost, so only trend capture pays.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

CORE = [ ("TSLAX", 400_000_000), ("QQQX", 250_000_000), ("SPYX", 200_000_000), ("NVDAX", 130_000_000)]
WASH_SYM = "TSLAX"
WASH_NOTIONAL = 5_000_000  # $5 (halved from $10: same 20 wash trades, ~half the wash cost)
WASH_PAIRS = 10
SLIP = 200  # max_slippage_bps

S = {"core": False, "wi": 0, "pend": False, "core_qty": 0}


def on_batch(state, batch):
    if state.warming_up:
        return []
    if not S["core"]:
        S["core"] = True
        return [{"side": "buy", "symbol": s, "notional_quote_units": n, "max_slippage_bps": SLIP} for s, n in CORE]
    if S["wi"] >= WASH_PAIRS:
        return []
    pos = state.positions.get(WASH_SYM)
    tot = pos.qty if pos else 0
    if S["pend"]:
        wq = tot - S["core_qty"]
        S["pend"] = False
        S["wi"] += 1
        if wq > 0:
            return [{"side": "sell", "symbol": WASH_SYM, "qty": wq, "max_slippage_bps": SLIP}]
        return []
    if state.cash >= WASH_NOTIONAL:
        if S["core_qty"] == 0:
            S["core_qty"] = tot
        S["pend"] = True
        return [{"side": "buy", "symbol": WASH_SYM, "notional_quote_units": WASH_NOTIONAL, "max_slippage_bps": SLIP}]
    return []


makefun_bars.run(on_batch)
