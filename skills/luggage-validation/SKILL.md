---
name: luggage-validation
description: 智慧行李重量預測系統之資料品質檢查技能
---

# Luggage Data Validation

## 1. 技能目的

檢查智慧行李重量預測系統的 Excel 資料，
確保資料符合後續統計分析及蒙地卡羅模擬的需求。

## 2. 輸入資料（Input）

輸入檔案：luggage_Data.xlsx

包含五張工作表：

- Item_Weight：物品重量資料
- Luggage：行李箱重量資料
- Destination：目的地氣候資料
- Packing_Rule：物品攜帶規則
- Shopping：購物重量參數

## 3. 輸出結果（Output）

- 各項資料檢查結果
- 錯誤資料及所在位置
- 錯誤原因與修正建議
- 是否可以進入後續統計分析

## 4. 執行流程（Workflow）

1. 讀取 Excel 的五張工作表。
2. 檢查必要欄位與資料型態。
3. 檢查物品重量及行李箱重量。
4. 檢查購物重量參數。
5. 檢查氣候分類是否正確。
6. 檢查兩張物品表的名稱是否一致。
7. 檢查物品攜帶規則。
8. 檢查缺失值及重複資料。
9. 輸出檢查結果與修正建議。

## 5. 檢查規則（Validation Rules）

### 5.1 物品與行李箱重量

0 < Min_g <= Weight_g <= Max_g

### 5.2 購物重量

0 <= Min_g <= Mode_g <= Max_g

不購物時允許三個重量參數皆為 0。

### 5.3 氣候分類

- 炎熱：Temperature_C >= 25
- 溫暖：18 <= Temperature_C < 25
- 涼爽：10 <= Temperature_C < 18
- 寒冷：Temperature_C < 10

### 5.4 物品名稱

Item_Weight 與 Packing_Rule 的物品名稱
必須一致，且不得重複或缺失。

### 5.5 攜帶規則

Rule 僅允許：

- Daily
- Half
- Third
- Fixed

Hot、Warm、Cool、Cold
僅允許 0、1、2。

## 6. 使用限制（Limitations）

- 本技能僅檢查資料格式及邏輯合理性。
- 無法證明估計重量符合真實物品重量。
- 無法確認氣溫資料來源的真實性。
- 重量參數及攜帶規則包含模型假設。
- 不得自行捏造缺失資料。
- 未經使用者同意，不得修改原始 Excel。
- 若未實際執行程式，不得宣稱檢查通過。

## 7. 驗證方式（Verification）

正常案例：
使用完整且符合規則的 Excel 資料，
確認各項檢查皆能通過。

異常案例：
建立測試副本，刻意設定不合理的重量參數，
確認程式能找出錯誤並提出修正建議。

保留兩次測試的輸入、輸出及修正紀錄。

## 8. 執行方式（Execution）

使用 R 語言執行資料檢查程式：

Rscript skills/luggage-validation/validate.R luggage_Data.xlsx

AI 應先閱讀本技能說明，再執行檢查程式，
根據實際輸出整理檢查結果。

若發現錯誤，應通知使用者確認及修正，
不得直接進入後續統計分析。