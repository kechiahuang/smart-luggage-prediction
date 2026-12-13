
# 智慧行李重量預測系統與超重風險分析

Smart Luggage Weight Prediction System

國立政治大學｜115-1 程式設計與統計軟體期末專題

## 1. 專題介紹

本專題結合統計分析、蒙地卡羅模擬與互動式網站，
建立智慧行李重量預測系統。

使用者可以依照旅遊國家、季節、天數、
行李箱尺寸、購物程度及航空公司重量限制，
取得個人化行李清單、重量預測及超重風險分析。

本系統希望協助旅客在出國前規劃行李，
並提供購物重量及行李減量建議。

## 2. 系統功能

- 依旅遊條件產生建議行李清單
- 自訂物品攜帶數量
- 各項物品預測重量
- 出國及回國重量預測
- 95% 預測區間
- 超重機率與風險分級
- 行李重量機率分布圖
- 最大建議購物重量
- 購物程度敏感度分析
- 智慧行李減量建議
- 固定重量模型與機率模型比較
- Excel 與 CSV 行李清單下載

## 3. 統計方法

- 三角分配（Triangular Distribution）
- 期望值與變異數（Expectation and Variance）
- 蒙地卡羅模擬（Monte Carlo Simulation）
- 預測區間（Prediction Interval）
- 敏感度分析（Sensitivity Analysis）
- 貪婪演算法（Greedy Algorithm）

系統透過 10,000 次蒙地卡羅模擬，
估計行李重量分布及超重機率，
並以 5% 為風險決策目標。

## 4. 開發工具

- R
- Python 3.13
- Streamlit
- Pandas
- NumPy
- Matplotlib
- Openpyxl
- Pytest
- Visual Studio Code
- ChatGPT

## 5. 專題檔案架構

    project/
    ├── Analysis.R
    ├── Simulation.py
    ├── model.py
    ├── app.py
    ├── test_model.py
    ├── test_validation.py
    ├── luggage_Data.xlsx
    ├── requirements.txt
    ├── README.md
    ├── .gitignore
    ├── output/
    ├── figures/
    ├── skills/
    ├── tests/
    └── docs/

### 主要檔案說明

| 檔案 | 用途 |
|---|---|
| Analysis.R | 資料驗證與理論統計分析 |
| Simulation.py | 蒙地卡羅模擬及敏感度分析 |
| model.py | 核心重量預測模型 |
| app.py | Streamlit 互動式網站 |
| test_model.py | 模型數值驗證 |
| test_validation.py | 自動化測試 |
| luggage_Data.xlsx | 原始資料庫 |
| requirements.txt | Python 套件及版本 |
| output/ | 分析結果及模型資料 |
| figures/ | 統計分析圖表 |
| skills/ | 可重複使用的資料驗證技能 |
| tests/ | 測試資料 |
| docs/ | 專題開發與測試紀錄 |

## 6. 安裝與執行方式

### 6.1 安裝 Python 套件

    python -m pip install -r requirements.txt

### 6.2 執行 R 統計分析

    Rscript -e 'options(repos = c(CRAN = "https://cloud.r-project.org")); source("Analysis.R")'

### 6.3 執行 Python 模擬

    python Simulation.py

### 6.4 執行核心模型測試

    python test_model.py

### 6.5 執行自動化測試

    python -m pytest test_validation.py -v

### 6.6 啟動互動式網站

    python -m streamlit run app.py

## 7. 模型驗證

測試情境：

- 日本
- 冬天
- 7 天
- 28 吋行李箱
- 少量購物
- 23 kg 重量限制
- 10,000 次模擬

| 驗證項目 | R 理論值 | Python 模擬值 | 絕對誤差 |
|---|---:|---:|---:|
| 出國平均重量 | 15.71700 | 15.71938 | 0.00238 |
| 回國平均重量 | 16.88367 | 16.88451 | 0.00084 |
| 出國標準差 | 0.79550 | 0.78432 | 0.01119 |
| 回國標準差 | 0.85443 | 0.83881 | 0.01562 |

單位：kg。

四項比較結果均符合本專題設定的
0.05 kg 數值一致性容許誤差。

## 8. 模型限制

- 物品重量參數受到資料來源及估計假設限制。
- 假設各件物品重量彼此獨立。
- 預設攜帶數量不一定符合所有旅客的需求。
- 購物行為以不同程度的重量分配進行描述。
- 蒙地卡羅模擬存在抽樣誤差。
- 貪婪演算法不保證全域最佳解。
- 尚未以大量真實旅客秤重資料驗證預測準確度。

本系統僅提供旅行規劃與風險分析建議，
實際行李重量仍應以秤重結果為準。

## 9. AI 使用說明

本專題使用 ChatGPT 協助研究方法討論、
程式碼生成、語法解釋、介面設計及除錯。

專題需求、資料整理、方法選擇、
程式執行及結果驗證由組員負責。

## 10. 線上網站

[智慧行李重量預測系統](https://smart-luggage-2026.streamlit.app/)

本系統已部署至 Streamlit Community Cloud，
使用者可直接透過瀏覽器操作，無須另外安裝軟體。

## 11. 專題成員
應數四 黃可嘉
應數四 盧泱勻
應數四 陳星妤
