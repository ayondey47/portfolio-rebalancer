import pytest

from rebalkit import current_weights, drift, rebalance, Trade


def test_current_weights():
    w = current_weights({"A": 7500, "B": 2500})
    assert w == {"A": pytest.approx(0.75), "B": pytest.approx(0.25)}


def test_weights_require_positive_total():
    with pytest.raises(ValueError):
        current_weights({"A": 0, "B": 0})


def test_drift_signs():
    d = drift({"A": 8000, "B": 2000}, {"A": 0.6, "B": 0.4})
    assert d["A"] == pytest.approx(0.20)   # overweight
    assert d["B"] == pytest.approx(-0.20)  # underweight


def test_targets_must_sum_to_one():
    with pytest.raises(ValueError):
        drift({"A": 100}, {"A": 0.5})


def test_targets_reject_negative():
    with pytest.raises(ValueError):
        rebalance({"A": 100}, {"A": 1.2, "B": -0.2})


def test_already_balanced_no_trades():
    trades = rebalance({"A": 6000, "B": 4000}, {"A": 0.6, "B": 0.4})
    assert trades == []


def test_sell_overweight_buy_underweight():
    # 80/20 -> 60/40 on $10k: sell $2000 A, buy $2000 B.
    trades = rebalance({"A": 8000, "B": 2000}, {"A": 0.6, "B": 0.4})
    by_asset = {t.asset: t for t in trades}
    assert by_asset["A"].action == "sell"
    assert by_asset["A"].amount == pytest.approx(2000.0)
    assert by_asset["B"].action == "buy"
    assert by_asset["B"].amount == pytest.approx(2000.0)


def test_trades_net_to_zero_without_contribution():
    trades = rebalance({"A": 8500, "B": 1500}, {"A": 0.6, "B": 0.4})
    net = sum(t.amount if t.action == "buy" else -t.amount for t in trades)
    assert net == pytest.approx(0.0, abs=0.01)


def test_contribution_adds_buying_power():
    # $10k portfolio + $2k contribution; total $12k, all buys net to +$2k.
    trades = rebalance({"A": 8000, "B": 2000}, {"A": 0.6, "B": 0.4},
                       contribution=2000)
    net = sum(t.amount if t.action == "buy" else -t.amount for t in trades)
    assert net == pytest.approx(2000.0, abs=0.01)


def test_new_asset_in_target():
    # Adding asset C with a target but no holding => buy it.
    trades = rebalance({"A": 10000}, {"A": 0.7, "C": 0.3})
    by_asset = {t.asset: t for t in trades}
    assert by_asset["C"].action == "buy"
    assert by_asset["C"].amount == pytest.approx(3000.0)


def test_cash_flow_only_never_sells():
    # Underweight B should receive the whole contribution; no sells.
    trades = rebalance({"A": 8000, "B": 2000}, {"A": 0.6, "B": 0.4},
                       contribution=2000, cash_flow_only=True)
    assert all(t.action == "buy" for t in trades)
    total_bought = sum(t.amount for t in trades)
    assert total_bought == pytest.approx(2000.0, abs=0.01)


def test_cash_flow_only_targets_underweight():
    trades = rebalance({"A": 8000, "B": 2000}, {"A": 0.6, "B": 0.4},
                       contribution=2000, cash_flow_only=True)
    by_asset = {t.asset: t.amount for t in trades}
    # B is the only underweight one (A is overweight) so B gets all the cash.
    assert by_asset.get("B", 0) == pytest.approx(2000.0, abs=0.01)
    assert "A" not in by_asset


def test_cash_flow_only_requires_contribution():
    with pytest.raises(ValueError):
        rebalance({"A": 5000, "B": 5000}, {"A": 0.5, "B": 0.5},
                  cash_flow_only=True)


def test_min_trade_suppresses_small():
    # Tiny drift below the min_trade threshold => no trade.
    trades = rebalance({"A": 6001, "B": 3999}, {"A": 0.6, "B": 0.4},
                       min_trade=5.0)
    assert trades == []


def test_negative_contribution_rejected():
    with pytest.raises(ValueError):
        rebalance({"A": 100}, {"A": 1.0}, contribution=-10)
