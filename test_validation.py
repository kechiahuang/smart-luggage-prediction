import numpy as np
import pytest
from model import predict_luggage
from model import predict_luggage, get_packing_list

# 建立固定測試情境
@pytest.fixture(scope="module")
def prediction():

    return predict_luggage(
        country="日本",
        season="冬天",
        days=7,
        size=28,
        shopping_level="少量購物",
        weight_limit=23
    )


# 測試1：出國平均重量
def test_departure_mean(prediction):

    assert prediction["departure_mean"] == pytest.approx(
        15.717,
        abs=0.05
    )


# 測試2：回國平均重量
def test_return_mean(prediction):

    assert prediction["return_mean"] == pytest.approx(
        16.88367,
        abs=0.05
    )


# 測試3：出國標準差
def test_departure_sd(prediction):

    assert prediction["departure_sd"] == pytest.approx(
        0.7955004,
        abs=0.05
    )


# 測試4：回國標準差
def test_return_sd(prediction):

    assert prediction["return_sd"] == pytest.approx(
        0.8544256,
        abs=0.05
    )


# 測試5：超重機率必須介於0與1
def test_risk_range(prediction):

    assert 0 <= prediction["departure_risk"] <= 1

    assert 0 <= prediction["return_risk"] <= 1


# 測試6：回國平均重量不低於出國
def test_return_weight(prediction):

    assert (
        prediction["return_mean"]
        >= prediction["departure_mean"]
    )


# 測試7：預測區間上下限正確
def test_prediction_interval(prediction):

    assert (
        prediction["departure_pi"][0]
        <= prediction["departure_pi"][1]
    )

    assert (
        prediction["return_pi"][0]
        <= prediction["return_pi"][1]
    )


# 測試8：模擬結果可重現
def test_reproducibility(prediction):

    repeated = predict_luggage(
        country="日本",
        season="冬天",
        days=7,
        size=28,
        shopping_level="少量購物",
        weight_limit=23
    )

    assert (
        prediction["departure_mean"]
        == repeated["departure_mean"]
    )

    assert (
        prediction["return_mean"]
        == repeated["return_mean"]
    )

# ========================================
# Step 8.5 邊界值與異常情境測試
# ========================================

# 建立共用測試條件
default_conditions = {
    "country": "日本",
    "season": "冬天",
    "days": 7,
    "size": 28,
    "shopping_level": "少量購物",
    "weight_limit": 23
}


# 測試9：一天旅行
def test_one_day():

    climate, items = get_packing_list(
        "日本", "冬天", 1
    )

    daily_items = items[
        items["Rule"] == "Daily"
    ]

    assert not daily_items.empty
    assert (daily_items["Quantity"] == 0).all()


# 測試10：三十天旅行
def test_thirty_days():

    conditions = default_conditions.copy()
    conditions["days"] = 30

    result = predict_luggage(**conditions)

    assert np.isfinite(result["departure_mean"])
    assert result["departure_mean"] > 0


# 測試11：所有物品數量為零
def test_zero_quantities():

    climate, items = get_packing_list(
        "日本", "冬天", 7
    )

    quantities = {
        name: 0
        for name in items["Item"]
    }

    result = predict_luggage(
        **default_conditions,
        custom_quantities=quantities
    )

    assert result["departure_mean"] > 0

    assert (
        result["packing_list"]["Total_Mean_g"].sum()
        == 0
    )


# 測試12：不購物
def test_no_shopping():

    conditions = default_conditions.copy()
    conditions["shopping_level"] = "不購物"

    result = predict_luggage(**conditions)

    np.testing.assert_array_equal(
        result["departure_sim"],
        result["return_sim"]
    )


# 測試13：降低重量限制
def test_lower_weight_limit():

    conditions = default_conditions.copy()

    original = predict_luggage(**conditions)

    conditions["weight_limit"] = 15

    adjusted = predict_luggage(**conditions)

    assert (
        adjusted["departure_risk"]
        >= original["departure_risk"]
    )

    assert (
        adjusted["return_risk"]
        >= original["return_risk"]
    )


# 測試14：增加攜帶數量
def test_increased_quantity():

    climate, items = get_packing_list(
        "日本", "冬天", 7
    )

    original_qty = int(
        items.loc[
            items["Item"] == "襪子",
            "Quantity"
        ].iloc[0]
    )

    original = predict_luggage(
        **default_conditions
    )

    adjusted = predict_luggage(
        **default_conditions,
        custom_quantities={
            "襪子": original_qty + 10
        }
    )

    assert (
        adjusted["departure_mean"]
        > original["departure_mean"]
    )

    assert (
        adjusted["return_mean"]
        > original["return_mean"]
    )


# 測試15：不合理的重量限制
def test_invalid_weight_limit():

    conditions = default_conditions.copy()
    conditions["weight_limit"] = 0

    with pytest.raises(ValueError):

        predict_luggage(**conditions)


# 測試16：負數攜帶數量
def test_negative_quantity():

    with pytest.raises(ValueError):

        predict_luggage(
            **default_conditions,
            custom_quantities={"襪子": -1}
        )


# 測試17：非整數攜帶數量
def test_decimal_quantity():

    with pytest.raises(ValueError):

        predict_luggage(
            **default_conditions,
            custom_quantities={"襪子": 1.5}
        )


# 測試18：不合理的模擬次數
def test_invalid_simulation_count():

    with pytest.raises(ValueError):

        predict_luggage(
            **default_conditions,
            n_sim=0
        )
