"""Portfolio rebalancing maths.

Holdings and targets are dicts keyed by asset ticker. Holdings map to current
market value; targets map to desired weights (which must sum to ~1.0). All money
is in the same currency.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

_TOL = 1e-6


@dataclass(frozen=True)
class Trade:
    asset: str
    action: str   # "buy" or "sell"
    amount: float  # positive currency amount


def _validate_targets(targets: Dict[str, float]) -> None:
    if not targets:
        raise ValueError("targets cannot be empty")
    if any(w < 0 for w in targets.values()):
        raise ValueError("target weights cannot be negative")
    total = sum(targets.values())
    if abs(total - 1.0) > 1e-4:
        raise ValueError(f"target weights must sum to 1.0 (got {total:.4f})")


def current_weights(holdings: Dict[str, float]) -> Dict[str, float]:
    """Fraction of the portfolio held in each asset."""
    total = sum(holdings.values())
    if total <= 0:
        raise ValueError("total portfolio value must be positive")
    return {k: v / total for k, v in holdings.items()}


def drift(holdings: Dict[str, float], targets: Dict[str, float]) -> Dict[str, float]:
    """Signed drift (current weight − target weight) for every asset.

    A positive value is overweight (sell candidate); negative is underweight.
    Assets present in either dict are included.
    """
    _validate_targets(targets)
    weights = current_weights(holdings)
    assets = set(holdings) | set(targets)
    return {a: weights.get(a, 0.0) - targets.get(a, 0.0) for a in assets}


def rebalance(
    holdings: Dict[str, float],
    targets: Dict[str, float],
    contribution: float = 0.0,
    *,
    cash_flow_only: bool = False,
    min_trade: float = 0.0,
) -> List[Trade]:
    """Compute trades to move *holdings* toward *targets*.

    contribution:    new cash added to the portfolio before rebalancing.
    cash_flow_only:  if True, only buy (never sell) — direct the contribution to
                     the most underweight assets. Requires contribution > 0.
    min_trade:       suppress trades smaller than this amount (rounding noise).

    Returns a list of ``Trade`` sorted by descending amount.
    """
    _validate_targets(targets)
    if contribution < 0:
        raise ValueError("contribution cannot be negative")

    current_total = sum(holdings.values())
    new_total = current_total + contribution
    if new_total <= 0:
        raise ValueError("portfolio value after contribution must be positive")

    assets = set(holdings) | set(targets)
    desired = {a: targets.get(a, 0.0) * new_total for a in assets}
    held = {a: holdings.get(a, 0.0) for a in assets}

    trades: List[Trade] = []
    if cash_flow_only:
        if contribution <= 0:
            raise ValueError("cash_flow_only requires a positive contribution")
        # Distribute the contribution to underweight assets proportionally to
        # how far below target they are, never selling.
        shortfalls = {a: max(0.0, desired[a] - held[a]) for a in assets}
        total_short = sum(shortfalls.values())
        if total_short <= _TOL:
            return []
        budget = contribution
        for a in assets:
            if shortfalls[a] <= _TOL:
                continue
            buy = min(budget, contribution * shortfalls[a] / total_short)
            if buy >= min_trade and buy > _TOL:
                trades.append(Trade(a, "buy", round(buy, 2)))
    else:
        for a in assets:
            delta = desired[a] - held[a]
            if abs(delta) < max(min_trade, _TOL):
                continue
            action = "buy" if delta > 0 else "sell"
            trades.append(Trade(a, action, round(abs(delta), 2)))

    trades.sort(key=lambda t: t.amount, reverse=True)
    return trades
