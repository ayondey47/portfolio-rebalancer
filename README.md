# Portfolio Rebalancer

[![tests](https://github.com/ayondey47/portfolio-rebalancer/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/portfolio-rebalancer/actions/workflows/tests.yml)

A dependency-free tool that compares your **current holdings** to a **target
allocation**, shows each position's drift, and computes the buy/sell trades to
rebalance. It can fold in a new cash **contribution**, and supports **cash-flow
rebalancing** — directing new money to underweight assets without selling
(handy for taxable accounts).

## Install

Python 3.10+ standard library only.

```bash
git clone https://github.com/ayondey47/portfolio-rebalancer.git
cd portfolio-rebalancer
```

## Usage

Holdings are `TICKER:VALUE`; targets are `TICKER:WEIGHT` (weights sum to 1).

```bash
python cli.py --hold VTI:7000 BND:2000 VXUS:1000 \
              --target VTI:0.6 BND:0.3 VXUS:0.1 --contribution 2000
```

```
Asset          Value   Current   Target    Drift
BND            2,000     20.0%    30.0%   -10.0%
VTI            7,000     70.0%    60.0%   +10.0%
VXUS           1,000     10.0%    10.0%    +0.0%

Trades (contribution $2,000):
  BUY  $  1,600.00  BND
  BUY  $    200.00  VTI
  BUY  $    200.00  VXUS
```

Add `--cash-flow-only` to invest the contribution without any sells, or
`--min-trade 50` to suppress trades smaller than $50.

## Library use

```python
from rebalkit import current_weights, drift, rebalance

drift({"A": 8000, "B": 2000}, {"A": 0.6, "B": 0.4})   # {'A': +0.20, 'B': -0.20}

rebalance({"A": 8000, "B": 2000}, {"A": 0.6, "B": 0.4})
# [Trade('A', 'sell', 2000.0), Trade('B', 'buy', 2000.0)]

rebalance({"A": 8000, "B": 2000}, {"A": 0.6, "B": 0.4},
          contribution=2000, cash_flow_only=True)
# [Trade('B', 'buy', 2000.0)]   # no sells
```

Target weights must sum to 1.0 (validated). Without a contribution the buys and
sells net to zero; with one, the net equals the contribution.

## Tests

```bash
python -m pytest
```

15 tests cover weight/drift computation, the sell-overweight/buy-underweight
trades netting to zero, contribution buying power, a brand-new target asset,
cash-flow-only never selling and targeting underweights, the `min_trade`
threshold, and target-sum / negative-input validation.

## License

MIT — see [LICENSE](LICENSE).
