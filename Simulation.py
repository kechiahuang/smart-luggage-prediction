import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# 讀取 R 輸出的資料

item = pd.read_csv("output/item_statistics.csv")

luggage = pd.read_csv("output/luggage_statistics.csv")

destination = pd.read_csv("output/destination.csv")

packing = pd.read_csv("output/packing_rules.csv")

shopping = pd.read_csv("output/shopping_statistics.csv")

# 確認資料筆數

print("物品資料：", len(item))
print("行李箱資料：", len(luggage))
print("目的地資料：", len(destination))
print("攜帶規則：", len(packing))
print("購物資料：", len(shopping))

# 6.2 使用者輸入條件

country = "日本"
season = "冬天"
days = 7
size = 28
shopping_level = "少量購物"
weight_limit = 23

# 模擬次數
n_sim = 10000

# 設定隨機種子
rng = np.random.default_rng(123)

selected_destination = destination[
    (destination["Country"] == country) &
    (destination["Season"] == season)
]

climate = selected_destination["Climate"].iloc[0]

print("目的地：", country)
print("季節：", season)
print("氣候：", climate)

climate_map = {
    "炎熱": "Hot",
    "溫暖": "Warm",
    "涼爽": "Cool",
    "寒冷": "Cold"
}

climate_column = climate_map[climate]

print("對應攜帶規則：", climate_column)

packing["Multiplier"] = packing[climate_column]

import math

def base_quantity(rule, days):
    if rule == "Daily":
        return days
    elif rule == "Half":
        return math.ceil(days / 2)
    elif rule == "Third":
        return math.ceil(days / 3)
    elif rule == "Fixed":
        return 1
    else:
        raise ValueError("未知的攜帶規則")

packing["Base_Qty"] = [
    base_quantity(rule, days)
    for rule in packing["Rule"]
]

packing["Quantity"] = (
    packing["Base_Qty"] * packing["Multiplier"]
)

packing_result = pd.merge(
    item,
    packing,
    on="Item"
)

packing_list = packing_result[
    packing_result["Quantity"] > 0
]

print(packing_list[
    ["Item", "Quantity", "Unit"]
].to_string(index=False))

sample = rng.triangular(
    left=100,
    mode=210,
    right=350,
    size=10000
)

print("模擬平均重量：", np.mean(sample))
print("模擬標準差：", np.std(sample))
print("最小重量：", np.min(sample))
print("最大重量：", np.max(sample))

plt.hist(sample,
         bins=30,
         density=True,
         color="skyblue",
         edgecolor="black")

plt.axvline(210,
            color="red",
            linestyle="--",
            label="Mode")

plt.title("Triangular Distribution Simulation")
plt.xlabel("Weight (g)")
plt.ylabel("Density")
plt.legend()
plt.show()

def simulate_weight(a, b, c, size):
    if a == c:
        return np.full(size, a)
    else:
        return rng.triangular(a, b, c, size=size)

# 重新設定隨機種子

rng = np.random.default_rng(123)

# 建立 10000 筆初始重量

item_sim = np.zeros(n_sim)

# 逐一模擬每種物品

for i, row in packing_result.iterrows():

    quantity = int(row["Quantity"])

    for j in range(quantity):

        item_sim += simulate_weight(
            row["Min_g"],
            row["Weight_g"],
            row["Max_g"],
            n_sim
        )

selected_luggage = luggage[
    luggage["Size_inch"] == size
].iloc[0]

luggage_sim = simulate_weight(
    selected_luggage["Min_g"],
    selected_luggage["Weight_g"],
    selected_luggage["Max_g"],
    n_sim
)

selected_shopping = shopping[
    shopping["Shopping_Level"] == shopping_level
].iloc[0]

shopping_sim = simulate_weight(
    selected_shopping["Min_g"],
    selected_shopping["Mode_g"],
    selected_shopping["Max_g"],
    n_sim
)

departure_sim = (item_sim + luggage_sim) / 1000
return_sim = departure_sim + shopping_sim / 1000

print("出國模擬次數：", len(departure_sim))
print("回國模擬次數：", len(return_sim))

print("出國平均重量：", round(np.mean(departure_sim), 2), "kg")
print("回國平均重量：", round(np.mean(return_sim), 2), "kg")

print("出國標準差：", round(np.std(departure_sim), 2), "kg")
print("回國標準差：", round(np.std(return_sim), 2), "kg")

departure_overweight = np.sum(
    departure_sim > weight_limit
)

return_overweight = np.sum(
    return_sim > weight_limit
)

print("出國超重次數：", departure_overweight)
print("回國超重次數：", return_overweight)

departure_risk = departure_overweight / n_sim

return_risk = return_overweight / n_sim

print(f"出國超重機率：{departure_risk:.2%}")
print(f"回國超重機率：{return_risk:.2%}")

def risk_level(probability):
    if probability < 0.05:
        return "低風險"
    elif probability < 0.20:
        return "中風險"
    elif probability < 0.50:
        return "高風險"
    else:
        return "極高風險"

print("出國風險等級：", risk_level(departure_risk))
print("回國風險等級：", risk_level(return_risk))

departure_lower = np.percentile(departure_sim, 2.5)
departure_upper = np.percentile(departure_sim, 97.5)

return_lower = np.percentile(return_sim, 2.5)
return_upper = np.percentile(return_sim, 97.5)

print(f"出國95%預測區間：{departure_lower:.2f} ～ {departure_upper:.2f} kg")

print(f"回國95%預測區間：{return_lower:.2f} ～ {return_upper:.2f} kg")

r_result = pd.read_csv("output/weight_result.csv")

print(r_result)

comparison = pd.DataFrame({
    "Stage": ["出國", "回國"],

    "R_Mean": r_result["Expected_kg"],

    "Python_Mean": [
        np.mean(departure_sim),
        np.mean(return_sim)
    ],

    "R_SD": r_result["SD_kg"],

    "Python_SD": [
        np.std(departure_sim),
        np.std(return_sim)
    ]
})

print(comparison.round(4).to_string(index=False))

comparison["Mean_Error"] = abs(
    comparison["R_Mean"] -
    comparison["Python_Mean"]
)

comparison["SD_Error"] = abs(
    comparison["R_SD"] -
    comparison["Python_SD"]
)

print(comparison.round(4).to_string(index=False))

comparison["Validation"] = np.where(
    (comparison["Mean_Error"] <= 0.05) &
    (comparison["SD_Error"] <= 0.05),
    "PASS",
    "FAIL"
)

print(comparison.round(4).to_string(index=False))

comparison.to_csv(
    "output/model_validation.csv",
    index=False,
    encoding="utf-8-sig"
)

plt.figure(figsize=(10, 6))

plt.hist(
    departure_sim,
    bins=40,
    density=True,
    alpha=0.5,
    color="skyblue",
    label="Departure"
)

plt.hist(
    return_sim,
    bins=40,
    density=True,
    alpha=0.5,
    color="orange",
    label="Return"
)

plt.axvline(
    weight_limit,
    color="red",
    linestyle="--",
    linewidth=2,
    label="Weight Limit"
)

plt.title("Luggage Weight Distribution")
plt.xlabel("Weight (kg)")
plt.ylabel("Density")
plt.legend()
plt.tight_layout()

plt.savefig(
    "figures/luggage_distribution.png",
    dpi=300
)

plt.show()

rng = np.random.default_rng(456)

sensitivity_results = []

for i, row in shopping.iterrows():

    # 模擬購物重量
    shop_sim = simulate_weight(
        row["Min_g"],
        row["Mode_g"],
        row["Max_g"],
        n_sim
    )

    # 計算回國重量
    total_sim = departure_sim + shop_sim / 1000

    # 計算平均重量
    mean_weight = np.mean(total_sim)

    # 計算超重機率
    risk = np.mean(total_sim > weight_limit)

    # 儲存結果
    sensitivity_results.append({
        "Shopping_Level": row["Shopping_Level"],
        "Mean_kg": mean_weight,
        "Overweight_Risk": risk,
        "Risk_Level": risk_level(risk)
    })

sensitivity = pd.DataFrame(sensitivity_results)

print(sensitivity.round(4).to_string(index=False))

plt.figure(figsize=(8, 5))

plt.bar(
    ["None", "Light", "Medium", "Heavy"],
    sensitivity["Overweight_Risk"] * 100,
    color=["seagreen", "skyblue", "orange", "tomato"]
)

plt.axhline(
    5,
    color="red",
    linestyle="--",
    label="5% Risk Threshold"
)

plt.title("Shopping Sensitivity Analysis")
plt.xlabel("Shopping Level")
plt.ylabel("Overweight Probability (%)")
plt.ylim(0, 110)
plt.legend()
plt.tight_layout()

plt.savefig(
    "figures/shopping_sensitivity.png",
    dpi=300
)

plt.show()

sensitivity.to_csv(
    "output/shopping_sensitivity.csv",
    index=False,
    encoding="utf-8-sig"
)

acceptable_risk = 0.05

# 計算出國重量第95百分位數

departure_q95 = np.percentile(
    departure_sim,
    (1 - acceptable_risk) * 100
)

# 計算最大建議購物重量

max_shopping = max(
    0,
    weight_limit - departure_q95
)

print(f"可接受超重機率：{acceptable_risk:.0%}")
print(f"出國重量第95百分位數：{departure_q95:.2f} kg")
print(f"最大建議購物重量：{max_shopping:.2f} kg")

acceptable_risk = 0.05

# 計算出國重量第95百分位數

departure_q95 = np.percentile(
    departure_sim,
    (1 - acceptable_risk) * 100
)

# 計算最大建議購物重量

max_shopping = max(
    0,
    weight_limit - departure_q95
)

print(f"可接受超重機率：{acceptable_risk:.0%}")
print(f"出國重量第95百分位數：{departure_q95:.2f} kg")
print(f"最大建議購物重量：{max_shopping:.2f} kg")

recommended_return = departure_sim + max_shopping

recommended_risk = np.mean(
    recommended_return > weight_limit
)

print(f"建議重量下的超重機率：{recommended_risk:.2%}")

if recommended_risk <= acceptable_risk:
    print("符合可接受的超重風險")
else:
    print("目前行李重量過高，建議減少原有物品")

def predict_luggage(country, season, days, size,
                    shopping_level, weight_limit,
                    n_sim=10000):

    rng = np.random.default_rng(123)

    # 1. 查詢目的地氣候
    selected = destination[
        (destination["Country"] == country) &
        (destination["Season"] == season)
    ]

    if len(selected) != 1:
        raise ValueError("找不到唯一的目的地資料")

    climate = selected["Climate"].iloc[0]
    climate_column = climate_map[climate]

    # 2. 計算物品攜帶數量
    rules = packing.copy()

    rules["Multiplier"] = rules[climate_column]

    rules["Base_Qty"] = [
        base_quantity(rule, days)
        for rule in rules["Rule"]
    ]

    rules["Quantity"] = (
        rules["Base_Qty"] * rules["Multiplier"]
    )

    # 3. 合併物品資料
    result = pd.merge(item, rules, on="Item")

    # 4. 建立區域抽樣函數
    def draw(a, b, c):
        if a == c:
            return np.full(n_sim, a)
        return rng.triangular(a, b, c, n_sim)

    # 5. 模擬物品重量
    item_sim = np.zeros(n_sim)

    for i, row in result.iterrows():
        for j in range(int(row["Quantity"])):
            item_sim += draw(
                row["Min_g"],
                row["Weight_g"],
                row["Max_g"]
            )

    # 6. 模擬行李箱重量
    bag = luggage[
        luggage["Size_inch"] == size
    ].iloc[0]

    luggage_sim = draw(
        bag["Min_g"],
        bag["Weight_g"],
        bag["Max_g"]
    )

    # 7. 模擬購物重量
    shop = shopping[
        shopping["Shopping_Level"] == shopping_level
    ].iloc[0]

    shopping_sim = draw(
        shop["Min_g"],
        shop["Mode_g"],
        shop["Max_g"]
    )

    # 8. 出國及回國重量
    departure = (item_sim + luggage_sim) / 1000
    returning = departure + shopping_sim / 1000

    # 9. 超重機率
    departure_risk = np.mean(departure > weight_limit)
    return_risk = np.mean(returning > weight_limit)

    # 10. 最大建議購物重量
    max_shopping = max(
        0,
        weight_limit - np.percentile(departure, 95)
    )

    # 11. 整合預測結果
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
        "departure_pi": np.percentile(departure, [2.5, 97.5]),
        "return_pi": np.percentile(returning, [2.5, 97.5]),
        "max_shopping": max_shopping,
        "shopping_feasible": departure_risk <= 0.05,
        "departure_sim": departure,
        "return_sim": returning
    }

prediction = predict_luggage(
    country="日本",
    season="冬天",
    days=7,
    size=28,
    shopping_level="少量購物",
    weight_limit=23
)

print("目的地氣候：", prediction["climate"])

print("出國預測重量：",
      round(prediction["departure_mean"], 2), "kg")

print("回國預測重量：",
      round(prediction["return_mean"], 2), "kg")

print(f'出國超重機率：{prediction["departure_risk"]:.2%}')

print(f'回國超重機率：{prediction["return_risk"]:.2%}')

print("最大建議購物重量：",
      round(prediction["max_shopping"], 2), "kg")

if not prediction["shopping_feasible"]:
    print("即使不購物，超重風險仍超過5%，建議減少行李。")














