#!/usr/bin/env python3
"""Command-line interface for rebalkit.

Holdings are TICKER:VALUE, targets are TICKER:WEIGHT (weights sum to 1):

    python cli.py --hold VTI:7000 BND:2000 VXUS:1000 \
                  --target VTI:0.6 BND:0.3 VXUS:0.1 --contribution 2000

    python cli.py --hold VTI:7000 BND:3000 --target VTI:0.6 BND:0.4 \
                  --contribution 1000 --cash-flow-only
"""
import argparse


def _pairs(items, cast=float):
    out = {}
    for it in items:
        k, v = it.split(":")
        out[k] = cast(v)
    return out


def main(argv=None) -> int:
    from rebalkit import current_weights, drift, rebalance

    parser = argparse.ArgumentParser(description="Portfolio rebalancer.")
    parser.add_argument("--hold", nargs="+", required=True, metavar="TICKER:VALUE")
    parser.add_argument("--target", nargs="+", required=True, metavar="TICKER:WEIGHT")
    parser.add_argument("--contribution", type=float, default=0.0)
    parser.add_argument("--cash-flow-only", action="store_true",
                        help="invest the contribution without selling")
    parser.add_argument("--min-trade", type=float, default=0.0)
    args = parser.parse_args(argv)

    holdings = _pairs(args.hold)
    targets = _pairs(args.target)

    weights = current_weights(holdings)
    d = drift(holdings, targets)
    total = sum(holdings.values())
    print(f"Current portfolio: ${total:,.2f}")
    print(f"{'Asset':<8}{'Value':>12}{'Current':>10}{'Target':>9}{'Drift':>9}")
    for a in sorted(set(holdings) | set(targets)):
        print(f"{a:<8}{holdings.get(a,0):>12,.0f}{weights.get(a,0)*100:>9.1f}%"
              f"{targets.get(a,0)*100:>8.1f}%{d[a]*100:>+8.1f}%")

    trades = rebalance(holdings, targets, args.contribution,
                       cash_flow_only=args.cash_flow_only, min_trade=args.min_trade)
    print(f"\nTrades (contribution ${args.contribution:,.0f}"
          f"{', cash-flow only' if args.cash_flow_only else ''}):")
    if not trades:
        print("  already balanced — no trades")
    for t in trades:
        print(f"  {t.action.upper():<4} ${t.amount:>10,.2f}  {t.asset}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
