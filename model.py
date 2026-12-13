import pandas as pd
import numpy as np
import math
from pathlib import Path

# 設定資料路徑
DATA = Path(__file__).resolve().parent / "output"

# 讀取 R 輸出的資料
item = pd.read_csv(DATA / "item_statistics.csv")
luggage = pd.read_csv(DATA / "luggage_statistics.csv")
destination = pd.read_csv(DATA / "destination.csv")
packing = pd.read_csv(DATA / "packing_rules.csv")
shopping = pd.read_csv(DATA / "shopping_statistics.csv")

# 氣候名稱轉換
climate_map = {
    "炎熱": "Hot",
    "溫暖": "Warm",
    "涼爽": "Cool",
    "寒冷": "Cold"
}


# 計算基礎攜帶數量
def base_quantity(rule, days):
    if rule == "Daily":
        return max(0, days - 1)
    elif rule == "Half":
        return math.ceil(days / 2)
    elif rule == "Third":
        return math.ceil(days / 3)
    elif rule == "Fixed":
        return 1
    else:
        raise ValueError("未知的攜帶規則")


# 判斷風險等級
def risk_level(probability):
    if probability < 0.05:
        return "低風險"
    elif probability < 0.20:
        return "中風險"
    elif probability < 0.50:
        return "高風險"
    else:
        return "極高風險"


# 建立建議行李清單
def get_packing_list(country, season, days):

    if not isinstance(days, int) or days < 1:
        raise ValueError("旅遊天數必須為正整數")

    selected = destination[
        (destination["Country"] == country) &
        (destination["Season"] == season)
    ]

    if len(selected) != 1:
        raise ValueError("找不到唯一的目的地資料")

    climate = selected["Climate"].iloc[0]
    climate_column = climate_map[climate]

    rules = packing.copy()

    rules["Multiplier"] = rules[climate_column]

    rules["Base_Qty"] = [
        base_quantity(rule, days)
        for rule in rules["Rule"]
    ]

    rules["Quantity"] = (
        rules["Base_Qty"] * rules["Multiplier"]
    )

    result = pd.merge(
        item,
        rules,
        on="Item",
        validate="one_to_one"
    )

    return climate, result


# 完整行李重量預測函數
def predict_luggage(country, season, days, size,
                    shopping_level, weight_limit,
                    custom_quantities=None,
                    n_sim=10000):

    # 檢查輸入條件
    if not np.isfinite(weight_limit) or weight_limit <= 0:
        raise ValueError("重量上限必須大於0")

    if not isinstance(n_sim, int) or n_sim < 1:
        raise ValueError("模擬次數必須為正整數")

    rng = np.random.default_rng(123)

    # 取得建議行李清單
    climate, result = get_packing_list(
        country, season, days
    )

    # 自訂物品數量
    if custom_quantities is not None:

        for name, quantity in custom_quantities.items():

            if name not in result["Item"].values:
                raise ValueError("未知的物品名稱")

            if not isinstance(quantity, (int, np.integer)) or quantity < 0:
                raise ValueError("物品數量必須為非負整數")

            result.loc[
                result["Item"] == name,
                "Quantity"
            ] = quantity

    # 三角分配抽樣
    def draw(a, b, c):

        if a == c:
            return np.full(n_sim, a)

        return rng.triangular(a, b, c, n_sim)

    # 模擬物品重量
    item_sim = np.zeros(n_sim)

    for i, row in result.iterrows():

        for j in range(int(row["Quantity"])):

            item_sim += draw(
                row["Min_g"],
                row["Weight_g"],
                row["Max_g"]
            )

    # 模擬行李箱重量
    selected_bag = luggage[
        luggage["Size_inch"] == size
    ]

    if len(selected_bag) != 1:
        raise ValueError("找不到指定行李箱")

    bag = selected_bag.iloc[0]

    luggage_sim = draw(
        bag["Min_g"],
        bag["Weight_g"],
        bag["Max_g"]
    )

    # 模擬購物重量
    selected_shop = shopping[
        shopping["Shopping_Level"] == shopping_level
    ]

    if len(selected_shop) != 1:
        raise ValueError("找不到指定購物程度")

    shop = selected_shop.iloc[0]

    shopping_sim = draw(
        shop["Min_g"],
        shop["Mode_g"],
        shop["Max_g"]
    )

    # 出國與回國重量
    departure = (item_sim + luggage_sim) / 1000

    returning = departure + shopping_sim / 1000

    # 超重機率
    departure_risk = np.mean(
        departure > weight_limit
    )

    return_risk = np.mean(
        returning > weight_limit
    )

    # 最大建議購物重量
    max_shopping = max(
        0,
        weight_limit - np.percentile(departure, 95)
    )

    # 固定重量基準模型
    baseline_departure = (
        (result["Quantity"] * result["Weight_g"]).sum()
        + bag["Weight_g"]
    ) / 1000

    baseline_return = (
        baseline_departure + shop["Mode_g"] / 1000
    )

    # 各物品預測重量
    result["Total_Mean_g"] = (
        result["Quantity"] * result["Mean_g"]
    )

    # 回傳預測結果
    return {
        "climate": climate,
        "packing_list": result,

        "departure_mean": np.mean(departure),
        "return_mean": np.mean(returning),

        "departure_sd": np.std(departure),
        "return_sd": np.std(returning),

        "departure_risk": departure_risk,
        "return_risk": return_risk,

        "departure_level": risk_level(departure_risk),
        "return_level": risk_level(return_risk),

        "departure_pi": np.percentile(
            departure, [2.5, 97.5]
        ),

        "return_pi": np.percentile(
            returning, [2.5, 97.5]
        ),

        "max_shopping": max_shopping,

        "shopping_feasible": departure_risk <= 0.05,

        "baseline_departure": baseline_departure,
        "baseline_return": baseline_return,

        "departure_sim": departure,
        "return_sim": returning
    }















