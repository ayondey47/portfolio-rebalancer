"""rebalkit — dependency-free portfolio rebalancing.

Given current holdings and a target allocation, compute each position's drift
from target and the buy/sell trades needed to rebalance — optionally investing a
new cash contribution without selling (cash-flow rebalancing).
"""
from .rebalance import (
    current_weights,
    drift,
    rebalance,
    Trade,
)

__all__ = ["current_weights", "drift", "rebalance", "Trade"]
