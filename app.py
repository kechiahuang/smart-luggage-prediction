import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from model import destination, luggage, shopping
from model import get_packing_list, predict_luggage
from io import BytesIO

# 網站基本設定

st.set_page_config(
    page_title="智慧行李重量預測系統",
    page_icon="🧳",
    layout="wide"
)

# Step 7.18.1 網站外觀美化


st.markdown("""
<style>

    /* 網站主要背景 */
    .stApp {
        background-color: #FAF8F3;
        color: #51463C;
    }

    /* 頂部工具列 */
    [data-testid="stHeader"] {
        background-color: #FAF8F3;
    }

    /* 主要內容區域 */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }

    /* 側邊欄 */
    [data-testid="stSidebar"] {
        background-color: #F0E9DD;
        color: #51463C;
    }

    /* 主標題 */
    h1 {
        color: #8B7355 !important;
        font-weight: 800;
    }

    /* 次標題 */
    h2 {
        color: #8B7355 !important;
        font-weight: 600;
    }

    h3 {
        color: #756047 !important;
    }

    /* 數值指標卡片 */
    [data-testid="stMetric"] {
        background-color: #FFFDFA;
        border: 1px solid #E5DCCD;
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 4px 12px rgba(139,115,85,0.08);
    }

    /* 指標數值 */
    [data-testid="stMetricValue"] {
        color: #756047;
        font-weight: bold;
    }

    /* 指標名稱 */
    [data-testid="stMetricLabel"] {
        color: #8B7355;
    }

    /* 一般按鈕及下載按鈕 */
    .stButton button,
    .stDownloadButton button {
        background-color: #D6C3A5;
        color: #51463C;
        border-radius: 12px;
        border: 1px solid #D6C3A5;
        font-weight: 600;
    }

    /* 滑鼠移到按鈕上 */
    .stButton button:hover,
    .stDownloadButton button:hover {
        background-color: #C4AD8B;
        color: #40352B;
        border-color: #C4AD8B;
    }

    /* 分隔線 */
    hr {
        border-color: #DDD2C1;
    }

    /* 展開式說明區塊 */
    [data-testid="stExpander"] {
        background-color: #FFFDFA;
        border-radius: 12px;
        border: 1px solid #E5DCCD;
    }

    /* 功能分頁 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #F0E9DD;
        border-radius: 12px;
        padding: 6px;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 8px;
        color: #8B7355;
        padding: 10px 16px;
    }

    .stTabs [aria-selected="true"] {
        background-color: #D6C3A5;
        color: #51463C;
        font-weight: bold;
    }
    /* 修正輸入欄位標籤文字 */
    [data-testid="stWidgetLabel"] p {
        color: #51463C !important;
        font-weight: 600;
    }

    /* 側邊欄文字 */
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p {
        color: #51463C !important;
    }

    /* 下拉選單背景及文字 */
    [data-baseweb="select"] > div {
        background-color: #FFFDFA !important;
        color: #51463C !important;
        border-color: #D6C3A5 !important;
    }

    [data-baseweb="select"] span {
        color: #51463C !important;
    }

    /* 數字輸入框 */
    [data-baseweb="input"],
    [data-baseweb="base-input"] {
        background-color: #FFFDFA !important;
        border-color: #D6C3A5 !important;
    }

    input {
        background-color: #FFFDFA !important;
        color: #51463C !important;
    }

    /* 數字加減按鈕 */
    [data-testid="stNumberInput"] button {
        background-color: #E8DFD0 !important;
        color: #51463C !important;
    }

    /* 下拉選單箭頭 */
    [data-baseweb="select"] svg {
        color: #8B7355 !important;
        fill: #8B7355 !important;
    }

    /* 下拉選單選項 */
    [role="listbox"],
    [role="option"] {
        background-color: #FFFDFA !important;
        color: #51463C !important;
    }

    [role="option"]:hover {
        background-color: #E8DFD0 !important;
    }
/* 隱藏右上角選單 */
#MainMenu {
    visibility: hidden;
}

[data-testid="stMainMenu"] {
    display: none !important;
}

/* 隱藏 Deploy 按鈕 */
[data-testid="stAppDeployButton"] {
    display: none !important;
}

/* 隱藏底部 Streamlit 標誌 */
footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# 網站標題

st.title("🧳 智慧行李重量預測系統")

st.subheader("Smart Luggage Weight Prediction System")

st.write(
    "透過統計分析與蒙地卡羅模擬，"
    "預測出國及回國行李重量，"
    "協助旅客降低行李超重風險。"
)

st.divider()

# 旅遊條件設定

st.sidebar.header("旅遊條件設定")

country = st.sidebar.selectbox(
    "旅遊國家",
    destination["Country"].unique()
)

season = st.sidebar.selectbox(
    "旅遊季節",
    destination["Season"].unique()
)

days = st.sidebar.number_input(
    "旅遊天數",
    min_value=1,
    max_value=30,
    value=7,
    step=1
)

size = st.sidebar.selectbox(
    "行李箱尺寸（吋）",
    sorted(luggage["Size_inch"].unique())
)

shopping_level = st.sidebar.selectbox(
    "購物程度",
    shopping["Shopping_Level"].unique()
)

weight_limit = st.sidebar.number_input(
    "航空公司行李重量限制（kg）",
    min_value=1.0,
    max_value=50.0,
    value=23.0,
    step=0.5
)

# 取得目的地氣候及建議清單

climate, packing_list = get_packing_list(
    country, season, days
)

st.header("旅遊資訊")

col1, col2, col3 = st.columns(3)

col1.metric("旅遊國家", country)
col2.metric("目的地氣候", climate)
col3.metric("旅遊天數", f"{days} 天")

st.divider()

# Step 功能分頁設定
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🧳 行李清單",
    "📊 重量與風險",
    "🛍️ 購物分析",
    "💡 減量建議",
    "📈 模型比較",
    "📥 下載清單"
])

with tab1:

    st.header("個人化行李清單")

    st.info(
        "點擊加減按鈕調整攜帶數量，"
        "系統將自動更新物品重量及超重風險。"
    )

    # 建立行李清單
    editable_list = packing_list[
        ["Item", "Quantity", "Mean_g"]
    ].copy().reset_index(drop=True)

    # 建立自訂數量字典
    custom_quantities = {}

    # 建立表格標題
    col1, col2, col3, col4 = st.columns(
        [2.5, 2, 2, 2]
    )

    col1.markdown("**物品名稱**")
    col2.markdown("**攜帶數量**")
    col3.markdown("**單件平均重量（g）**")
    col4.markdown("**預測總重量（kg）**")

    st.divider()

    # 逐一顯示每項物品
    for index, row in editable_list.iterrows():

        col1, col2, col3, col4 = st.columns(
            [2.5, 2, 2, 2],
            vertical_alignment="center"
        )

        item_name = row["Item"]
        mean_weight = row["Mean_g"]

        # 物品名稱
        with col1:

            st.write(item_name)

        # 攜帶數量：加減按鈕
        with col2:

            quantity = st.number_input(
                label=f"{item_name}攜帶數量",
                min_value=0,
                value=int(row["Quantity"]),
                step=1,
                format="%d",
                key=(
                    f"qty_{country}_{season}_"
                    f"{days}_{index}"
                ),
                label_visibility="collapsed"
            )

        # 單件平均重量
        with col3:

            st.write(f"{mean_weight:.1f}")

        # 預測總重量
        with col4:

            item_total = (
                quantity * mean_weight / 1000
            )

            st.write(f"{item_total:.3f}")

        # 保存使用者設定的數量
        custom_quantities[item_name] = int(quantity)

    # 建立修改後的行李清單
    edited_list = editable_list.copy()

    edited_list["Quantity"] = (
        edited_list["Item"].map(custom_quantities)
    )

    # 計算每項物品總重量
    edited_list["Total_Mean_kg"] = (
        edited_list["Quantity"] *
        edited_list["Mean_g"] / 1000
    )

    # 保留後續下載及分析功能使用
    weight_summary = edited_list.copy()

    # 計算所有物品總重量
    total_item_weight = (
        weight_summary["Total_Mean_kg"].sum()
    )

    st.divider()

    st.metric(
        "攜帶物品預測總重量",
        f"{total_item_weight:.2f} kg"
    )

    st.caption(
        "以上重量不包含行李箱本身及購物重量。"
    )


# 執行行李重量預測
prediction = predict_luggage(
    country=country,
    season=season,
    days=days,
    size=size,
    shopping_level=shopping_level,
    weight_limit=weight_limit,
    custom_quantities=custom_quantities
)

with tab2:
    st.header("行李重量預測結果")

    # 取得95%預測區間
    departure_lower, departure_upper = prediction["departure_pi"]
    return_lower, return_upper = prediction["return_pi"]

    # 顯示風險等級
    def show_risk(level):

        if level == "低風險":
            st.success("🟢 低風險")

        elif level == "中風險":
            st.warning("🟡 中風險")

        elif level == "高風險":
            st.warning("🟠 高風險")

        else:
            st.error("🔴 極高風險")


    col1, col2 = st.columns(2)

    # 出國預測結果
    with col1:

        st.subheader("🛫 出國行李")

        st.metric(
            "預測平均重量",
            f'{prediction["departure_mean"]:.2f} kg'
        )

        st.metric(
            "95% 預測區間",
            f"{departure_lower:.2f} – {departure_upper:.2f} kg"
        )

        st.metric(
            "超重機率",
            f'{prediction["departure_risk"]:.2%}'
        )

        show_risk(prediction["departure_level"])


    # 回國預測結果
    with col2:

        st.subheader("🛬 回國行李")

        st.metric(
            "預測平均重量",
            f'{prediction["return_mean"]:.2f} kg'
        )

        st.metric(
            "95% 預測區間",
            f"{return_lower:.2f} – {return_upper:.2f} kg"
        )

        st.metric(
            "超重機率",
            f'{prediction["return_risk"]:.2%}'
        )

        show_risk(prediction["return_level"])


    st.caption(
        "95% 預測區間為蒙地卡羅模擬結果的"
        "第 2.5 與第 97.5 百分位數。"
    )

    st.caption(
        "超重機率為模型估計結果，"
        "0.00% 不代表完全沒有超重的可能。"
    )

    with st.expander("查看風險等級判定標準"):

        st.markdown("""
        - 🟢 低風險：低於 5%
        - 🟡 中風險：5% 至未滿 20%
        - 🟠 高風險：20% 至未滿 50%
        - 🔴 極高風險：50% 以上

        以上為本系統自行設定的風險分級，
        並非航空公司的官方標準。
        """)

    # 行李重量機率分布圖

    st.divider()

    st.header("行李重量機率分布")

    st.write(
        "透過蒙地卡羅模擬，呈現出國與回國行李重量的"
        "可能分布，以及超過重量限制的風險。"
    )

    # 取得模擬結果
    departure_sim = prediction["departure_sim"]
    return_sim = prediction["return_sim"]

    # 建立共同的直方圖分組
    bins = np.histogram_bin_edges(
        np.concatenate([departure_sim, return_sim]),
        bins=50
    )

    # 建立圖表
    fig, ax = plt.subplots(figsize=(10, 5))

    # 出國重量分布
    ax.hist(
        departure_sim,
        bins=bins,
        density=True,
        alpha=0.6,
        color="steelblue",
        label="Departure"
    )

    # 回國重量分布
    ax.hist(
        return_sim,
        bins=bins,
        density=True,
        alpha=0.6,
        color="orange",
        label="Return"
    )

    # 航空公司重量限制
    ax.axvline(
        weight_limit,
        color="red",
        linestyle="--",
        linewidth=2,
        label=f"Weight Limit ({weight_limit:g} kg)"
    )

    # 設定橫軸範圍
    x_min = min(departure_sim.min(),
                return_sim.min(),
                weight_limit) - 0.5

    x_max = max(departure_sim.max(),
                return_sim.max(),
                weight_limit) + 0.5

    ax.set_xlim(x_min, x_max)

    # 標示超重區域
    ax.axvspan(
        weight_limit,
        x_max,
        color="red",
        alpha=0.08,
        label="Overweight Area"
    )

    # 圖表設定
    ax.set_title("Luggage Weight Distribution")
    ax.set_xlabel("Luggage Weight (kg)")
    ax.set_ylabel("Probability Density")

    ax.legend()
    ax.grid(alpha=0.2)

    fig.tight_layout()

    # 顯示於 Streamlit
    st.pyplot(fig)

    plt.close(fig)

    st.caption(
        "藍色代表出國重量分布，橘色代表回國重量分布，"
        "紅色虛線代表航空公司重量限制，"
        "紅色陰影代表超重區域。"
    )

with tab3:
    # 最大建議購物重量


    st.divider()

    st.header("智慧購物重量建議")

    st.write(
        "根據出國行李重量的第95百分位數，"
        "估計可以額外攜帶的購物重量，"
        "目標為將超重風險控制在約5%以內。"
    )

    # 計算出國重量的第95百分位數
    departure_q95 = np.percentile(
        departure_sim, 95
    )

    # 最大建議購物重量
    max_shopping = max(
        0, weight_limit - departure_q95
    )

    # 顯示重量資訊
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "航空公司重量限制",
            f"{weight_limit:.2f} kg"
        )

    with col2:
        st.metric(
            "出國重量第95百分位數",
            f"{departure_q95:.2f} kg"
        )

    with col3:
        st.metric(
            "最大建議購物重量",
            f"{max_shopping:.2f} kg"
        )

    # 判斷出國行李是否符合風險門檻
    if prediction["departure_risk"] > 0.05:

        st.error(
            "目前出國行李的超重機率已超過5%，"
            "建議先減少攜帶物品，再考慮購物。"
        )

    elif max_shopping <= 0:

        st.warning(
            "目前幾乎沒有安全的購物重量額度，"
            "建議減少行李重量。"
        )

    else:

        st.success(
            f"建議將新增購物商品的總重量"
            f"控制在 {max_shopping:.2f} kg 以內。"
        )

    # 判斷目前購物計畫的回國超重風險
    if prediction["return_risk"] > 0.05:

        st.warning(
            "目前選擇的購物程度可能使回國超重機率"
            "超過5%，建議降低購物程度或減少行李。"
        )

    st.caption(
        "此建議假設新增購物重量為固定值，"
        "並以目前統計模型估計，"
        "不保證實際行李一定不會超重。"
    )

    with st.expander("查看購物重量計算原理"):

        st.latex(
            r"W_{shopping}=\max(0,L-Q_{0.95}(W))"
        )

        st.markdown("""
        - L：航空公司行李重量限制。
        - W：出國行李重量。
        - Q：出國行李重量的第95百分位數。
        - 5% 為本系統設定的超重風險目標。
        """)


    #  購物程度敏感度分析


    st.divider()

    st.header("購物程度敏感度分析")

    st.write(
        "固定目前的旅遊條件及自訂行李清單，"
        "比較不同購物程度對回國重量及超重風險的影響。"
    )

    # 從資料庫取得所有購物程度
    shopping_levels = shopping["Shopping_Level"].tolist()

    sensitivity_results = []

    # 分別模擬每一種購物情境
    for level in shopping_levels:

        scenario = predict_luggage(
            country=country,
            season=season,
            days=days,
            size=size,
            shopping_level=level,
            weight_limit=weight_limit,
            custom_quantities=custom_quantities
        )

        sensitivity_results.append({
            "Shopping_Level": level,
            "Return_Mean": scenario["return_mean"],
            "Return_SD": scenario["return_sd"],
            "Return_Risk": scenario["return_risk"],
            "Risk_Level": scenario["return_level"]
        })

    # 建立敏感度分析資料表
    sensitivity_df = pd.DataFrame(
        sensitivity_results
    )

    # 顯示分析結果
    st.dataframe(
        sensitivity_df,
        hide_index=True,
        width="stretch",
        column_config={
            "Shopping_Level": "購物程度",

            "Return_Mean": st.column_config.NumberColumn(
                "回國平均重量（kg）",
                format="%.2f"
            ),

            "Return_SD": st.column_config.NumberColumn(
                "標準差（kg）",
                format="%.3f"
            ),

            "Return_Risk": st.column_config.NumberColumn(
                "回國超重機率",
                format="percent"
            ),

            "Risk_Level": "風險等級"
        }
    )

    # 根據風險設定長條圖顏色
    colors = []

    for risk in sensitivity_df["Return_Risk"]:

        if risk < 0.05:
            colors.append("seagreen")

        elif risk < 0.20:
            colors.append("gold")

        elif risk < 0.50:
            colors.append("orange")

        else:
            colors.append("firebrick")


    # 建立購物風險比較圖
    fig, ax = plt.subplots(figsize=(10, 5))

    x = np.arange(len(sensitivity_df))

    bars = ax.bar(
        x,
        sensitivity_df["Return_Risk"] * 100,
        color=colors,
        alpha=0.8
    )

    # 標示每一個長條的超重機率
    for bar, risk in zip(
        bars,
        sensitivity_df["Return_Risk"]
    ):

        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1,
            f"{risk:.2%}",
            ha="center"
        )

    # 5%風險目標線
    ax.axhline(
        5,
        color="red",
        linestyle="--",
        linewidth=1.5,
        label="5% Risk Threshold"
    )

    ax.set_xticks(x)

    ax.set_xticklabels(
        [f"Level {i+1}" for i in x]
    )

    ax.set_xlabel("Shopping Level")
    ax.set_ylabel("Overweight Probability (%)")
    ax.set_title("Shopping Sensitivity Analysis")

    ax.set_ylim(0, 110)

    ax.legend()
    ax.grid(axis="y", alpha=0.2)

    fig.tight_layout()

    st.pyplot(fig)

    plt.close(fig)

    # 說明圖表購物程度
    level_mapping = "；".join(
        f"Level {i+1}：{level}"
        for i, level in enumerate(shopping_levels)
    )

    st.caption(level_mapping)

    # 篩選符合5%風險目標的購物情境
    safe_options = sensitivity_df[
        sensitivity_df["Return_Risk"] <= 0.05
    ]

    if safe_options.empty:

        st.error(
            "目前所有購物情境的超重機率均超過5%，"
            "建議先減少行李重量。"
        )

    else:

        # 在符合風險門檻的情境中，
        # 選擇回國平均重量最高的購物程度
        recommended = safe_options.loc[
            safe_options["Return_Mean"].idxmax()
        ]

        st.success(
            f"建議購物程度："
            f'{recommended["Shopping_Level"]}，'
            f'預測回國平均重量為 '
            f'{recommended["Return_Mean"]:.2f} kg，'
            f'超重機率為 '
            f'{recommended["Return_Risk"]:.2%}。'
        )

    st.caption(
        "以上結果為固定目前行李配置下的模型估計，"
        "並非實際旅客超重機率的保證。"
    )


with tab4:
    # 智慧行李減量建議


    st.divider()

    st.header("智慧行李減量建議")

    st.write(
        "當回國超重機率超過5%時，"
        "系統將在保留基本旅行用品的條件下，"
        "提供行李減量建議。"
    )

    # 設定風險目標
    target_risk = 0.05

    # 必要用品：保留原本數量
    essential_items = [
        "內衣褲",
        "襪子",
        "充電器及充電線",
        "藥包",
        "盥洗用品"
    ]

    # 基本衣物：原本有攜帶時至少保留一件
    basic_items = [
        "夏天的衣服",
        "夏天的褲子",
        "薄外套",
        "冬天的衣服",
        "冬天的褲子",
        "大衣外套",
        "羽絨外套",
        "毛帽、圍巾"
    ]

    # 建立各物品單件平均重量字典
    item_weights = dict(
        zip(
            edited_list["Item"],
            edited_list["Mean_g"]
        )
    )

    # 建立最低保留數量
    minimum_quantities = {}

    for name, quantity in custom_quantities.items():

        if name in essential_items:
            minimum_quantities[name] = quantity

        elif name in basic_items:
            minimum_quantities[name] = min(1, quantity)

        else:
            minimum_quantities[name] = 0


    # 判斷是否需要減量
    if prediction["return_risk"] <= target_risk:

        st.success(
            "目前回國超重機率符合5%風險目標，"
            "暫時不需要減少行李。"
        )

    else:

        st.warning(
            "目前回國超重機率為 "
            f'{prediction["return_risk"]:.2%}，'
            "建議調整行李配置。"
        )

        # 避免直接修改原始行李清單
        suggested_quantities = custom_quantities.copy()

        adjusted_prediction = prediction

        # 使用貪婪演算法進行減量
        with st.spinner("正在計算行李減量建議..."):

            while adjusted_prediction["return_risk"] > target_risk:

                # 找出仍可減少的物品
                candidates = [
                    name
                    for name, quantity
                    in suggested_quantities.items()

                    if quantity > minimum_quantities[name]
                ]

                # 若已無可減少物品，停止
                if not candidates:
                    break

                # 選擇單件平均重量最大的物品
                selected_item = max(
                    candidates,
                    key=lambda name: item_weights[name]
                )

                # 減少一件
                suggested_quantities[selected_item] -= 1

                # 重新進行重量預測
                adjusted_prediction = predict_luggage(
                    country=country,
                    season=season,
                    days=days,
                    size=size,
                    shopping_level=shopping_level,
                    weight_limit=weight_limit,
                    custom_quantities=suggested_quantities
                )

        # 整理減量結果
        reduction_results = []

        for name, original_qty in custom_quantities.items():

            suggested_qty = suggested_quantities[name]

            reduced_qty = original_qty - suggested_qty

            if reduced_qty > 0:

                reduction_results.append({
                    "物品名稱": name,
                    "原本數量": original_qty,
                    "建議數量": suggested_qty,
                    "減少數量": reduced_qty,
                    "預計減重（kg）": (
                        reduced_qty *
                        item_weights[name] / 1000
                    )
                })

        # 顯示減量建議
        if reduction_results:

            reduction_df = pd.DataFrame(
                reduction_results
            )

            st.subheader("建議調整物品")

            st.dataframe(
                reduction_df,
                hide_index=True,
                width="stretch",
                column_config={
                    "預計減重（kg）":
                        st.column_config.NumberColumn(
                            format="%.3f"
                        )
                }
            )

            total_reduction = reduction_df[
                "預計減重（kg）"
            ].sum()

            st.metric(
                "預計減少物品重量",
                f"{total_reduction:.2f} kg"
            )

        # 比較調整前後結果
        st.subheader("調整前後比較")

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("**調整前**")

            st.metric(
                "回國平均重量",
                f'{prediction["return_mean"]:.2f} kg'
            )

            st.metric(
                "回國超重機率",
                f'{prediction["return_risk"]:.2%}'
            )

        with col2:

            st.markdown("**調整後**")

            st.metric(
                "回國平均重量",
                f'{adjusted_prediction["return_mean"]:.2f} kg'
            )

            st.metric(
                "回國超重機率",
                f'{adjusted_prediction["return_risk"]:.2%}'
            )

        # 判斷是否達成風險目標
        if adjusted_prediction["return_risk"] <= target_risk:

            st.success(
                "建議方案已符合5%超重風險目標。"
            )

        else:

            st.error(
                "在目前的必要用品保留限制下，"
                "仍無法達成5%超重風險目標。"
                "建議降低購物程度、調整行李箱，"
                "或確認是否可以增加航空行李額度。"
            )

    st.caption(
        "減量建議使用貪婪演算法，"
        "不保證為全域最佳解。"
        "實際攜帶數量仍應依照個人需求決定。"
    )

    st.caption(
        "系統僅提供建議，不會自動修改原始行李清單。"
    )

    with st.expander("查看智慧減量規則"):

        st.markdown("""
        - 必要用品：保留原本數量。
        - 基本衣物：原本有攜帶時至少保留一件。
        - 其他用品：允許減少至零件。
        - 每次優先減少可調整物品中平均重量最大者。
        - 每次減量後重新進行蒙地卡羅模擬。
        - 若無法達成風險目標，停止並顯示警告。
        """)


with tab5:
    # 固定重量模型與機率模型比較


    st.divider()

    st.header("固定重量模型與機率模型比較")

    st.write(
        "比較傳統固定重量估計方法與"
        "考慮重量不確定性的三角分配機率模型。"
    )

    # 取得固定重量模型結果
    baseline_departure = prediction["baseline_departure"]
    baseline_return = prediction["baseline_return"]

    # 取得機率模型結果
    probability_departure = prediction["departure_mean"]
    probability_return = prediction["return_mean"]

    # 建立模型比較表
    comparison_df = pd.DataFrame({
        "比較項目": [
            "出國重量（kg）",
            "回國重量（kg）",
            "出國標準差（kg）",
            "回國標準差（kg）",
            "出國超重機率",
            "回國超重機率",
            "出國95%預測區間",
            "回國95%預測區間"
        ],

        "固定重量模型": [
            f"{baseline_departure:.2f}",
            f"{baseline_return:.2f}",
            "未估計",
            "未估計",
            "未估計",
            "未估計",
            "未估計",
            "未估計"
        ],

        "三角分配機率模型": [
            f"{probability_departure:.2f}",
            f"{probability_return:.2f}",
            f'{prediction["departure_sd"]:.3f}',
            f'{prediction["return_sd"]:.3f}',
            f'{prediction["departure_risk"]:.2%}',
            f'{prediction["return_risk"]:.2%}',

            f'{prediction["departure_pi"][0]:.2f}'
            f' – {prediction["departure_pi"][1]:.2f}',

            f'{prediction["return_pi"][0]:.2f}'
            f' – {prediction["return_pi"][1]:.2f}'
        ]
    })

    st.dataframe(
        comparison_df,
        hide_index=True,
        width="stretch"
    )

    # 建立模型比較長條圖
    fig, ax = plt.subplots(figsize=(10, 5))

    x = np.arange(2)
    bar_width = 0.35

    fixed_values = [
        baseline_departure,
        baseline_return
    ]

    probability_values = [
        probability_departure,
        probability_return
    ]

    bars1 = ax.bar(
        x - bar_width / 2,
        fixed_values,
        bar_width,
        label="Fixed Weight Model",
        color="gray"
    )

    bars2 = ax.bar(
        x + bar_width / 2,
        probability_values,
        bar_width,
        label="Probabilistic Model",
        color="steelblue"
    )

    # 標示重量數值
    ax.bar_label(bars1, fmt="%.2f", padding=3)
    ax.bar_label(bars2, fmt="%.2f", padding=3)

    # 航空公司重量限制
    ax.axhline(
        weight_limit,
        color="red",
        linestyle="--",
        label=f"Weight Limit ({weight_limit:g} kg)"
    )

    ax.set_xticks(x)
    ax.set_xticklabels(["Departure", "Return"])

    ax.set_ylabel("Luggage Weight (kg)")
    ax.set_title("Fixed vs Probabilistic Model")

    ax.set_ylim(
        0,
        max(
            fixed_values + probability_values
            + [weight_limit]
        ) * 1.15
    )

    ax.legend()
    ax.grid(axis="y", alpha=0.2)

    fig.tight_layout()

    st.pyplot(fig)

    plt.close(fig)

    # 判斷固定模型是否預測超重
    st.subheader("模型決策比較")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**固定重量模型**")

        if baseline_return > weight_limit:
            st.error("預估回國行李超重")
        else:
            st.success("預估回國行李未超重")

        st.caption(
            "僅根據固定重量估計值進行判斷。"
        )

    with col2:

        st.markdown("**三角分配機率模型**")

        st.metric(
            "回國超重機率",
            f'{prediction["return_risk"]:.2%}'
        )

        show_risk(prediction["return_level"])

        st.caption(
            "考慮物品、行李箱及購物重量的不確定性。"
        )

    # 特別指出固定模型可能忽略的風險
    if (
        baseline_return <= weight_limit
        and prediction["return_risk"] > 0.05
    ):

        st.warning(
            "固定重量模型雖然預估未超重，"
            "但機率模型顯示超重風險已超過5%。"
            "建議保留更多行李重量空間。"
        )

    st.info(
        "機率模型能提供固定重量模型無法呈現的"
        "重量不確定性、超重機率及預測區間，"
        "有助於使用者進行風險導向的旅行規劃。"
    )

    st.caption(
        "本比較旨在說明兩種模型提供的資訊差異。"
        "尚未透過大量實際行李重量資料驗證，"
        "因此不能直接宣稱機率模型的預測準確度較高。"
    )


with tab6:
    #  下載個人化行李清單


    st.divider()

    st.header("下載個人化行李清單")

    st.write(
        "您可以下載目前的個人化行李清單，"
        "方便在出國前整理及確認攜帶物品。"
    )

    # 建立下載用的行李清單
    download_df = weight_summary.copy()

    # 只保留實際有攜帶的物品
    download_df = download_df[
        download_df["Quantity"] > 0
    ].copy()

    # 將欄位名稱轉換為中文
    download_df = download_df.rename(
        columns={
            "Item": "物品名稱",
            "Quantity": "攜帶數量",
            "Mean_g": "單件平均重量（g）",
            "Total_Mean_kg": "預測總重量（kg）"
        }
    )

    # 新增打包確認欄位
    download_df["打包確認"] = ""

    # 整理小數位數
    download_df["單件平均重量（g）"] = (
        download_df["單件平均重量（g）"].round(1)
    )

    download_df["預測總重量（kg）"] = (
        download_df["預測總重量（kg）"].round(3)
    )

    # 建立旅遊資訊表
    travel_info = pd.DataFrame({
        "項目": [
            "旅遊國家",
            "旅遊季節",
            "旅遊天數",
            "行李箱尺寸（吋）",
            "購物程度",
            "航空公司重量限制（kg）"
        ],
        "內容": [
            country,
            season,
            days,
            size,
            shopping_level,
            weight_limit
        ]
    })

    # 建立重量預測結果表
    prediction_summary = pd.DataFrame({
        "預測項目": [
            "出國平均重量（kg）",
            "回國平均重量（kg）",
            "出國超重機率",
            "回國超重機率",
            "出國風險等級",
            "回國風險等級",
            "出國95%預測區間（kg）",
            "回國95%預測區間（kg）",
            "最大建議購物重量（kg）"
        ],

        "預測結果": [
            round(prediction["departure_mean"], 2),
            round(prediction["return_mean"], 2),

            f'{prediction["departure_risk"]:.2%}',
            f'{prediction["return_risk"]:.2%}',

            prediction["departure_level"],
            prediction["return_level"],

            f'{prediction["departure_pi"][0]:.2f}'
            f' – {prediction["departure_pi"][1]:.2f}',

            f'{prediction["return_pi"][0]:.2f}'
            f' – {prediction["return_pi"][1]:.2f}',

            round(max_shopping, 2)
        ]
    })

    # 將三張資料表寫入 Excel
    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        travel_info.to_excel(
            writer,
            sheet_name="旅遊資訊",
            index=False
        )

        download_df.to_excel(
            writer,
            sheet_name="個人化行李清單",
            index=False
        )

        prediction_summary.to_excel(
            writer,
            sheet_name="重量預測結果",
            index=False
        )

    excel_buffer.seek(0)

    # 建立 CSV 下載資料
    csv_data = download_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    # 設定下載檔案名稱
    file_name = f"{country}_{season}_{days}天_行李清單"

    # 顯示下載按鈕
    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            label="📥 下載 Excel 行李清單",
            data=excel_buffer.getvalue(),
            file_name=f"{file_name}.xlsx",
            mime=(
                "application/vnd.openxmlformats-"
                "officedocument.spreadsheetml.sheet"
            ),
            width="stretch"
        )

    with col2:

        st.download_button(
            label="📥 下載 CSV 行李清單",
            data=csv_data,
            file_name=f"{file_name}.csv",
            mime="text/csv",
            width="stretch"
        )

    st.caption(
        "下載內容會依照目前的旅遊條件及自訂行李數量更新。"
        "預測結果僅供旅行規劃參考，"
        "實際重量仍應以秤重結果為準。"
    )
