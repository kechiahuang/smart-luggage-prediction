library(readxl)

# 取得輸入檔案
args <- commandArgs(trailingOnly = TRUE)

file <- if (length(args) > 0) {
  args[1]
} else {
  "luggage_Data.xlsx"
}

# 讀取五張工作表
item <- read_excel(file, sheet = "Item_Weight")
luggage <- read_excel(file, sheet = "Luggage")
destination <- read_excel(file, sheet = "Destination")
packing <- read_excel(file, sheet = "Packing_Rule")
shopping <- read_excel(file, sheet = "Shopping")

# 檢查必要欄位

required_columns <- function(data, columns, name) {
  missing <- setdiff(columns, names(data))
  
  if (length(missing) > 0) {
    stop(paste(name, "缺少欄位：",
               paste(missing, collapse = ", ")))
  }
}

required_columns(item,
                 c("ID", "Category", "Item", "Weight_g",
                   "Min_g", "Max_g", "Unit"), "Item_Weight")

required_columns(luggage,
                 c("ID", "Size_inch", "Weight_g",
                   "Min_g", "Max_g"), "Luggage")

required_columns(destination,
                 c("Country", "City", "Season",
                   "Temperature_C", "Climate"), "Destination")

required_columns(packing,
                 c("Item", "Hot", "Warm", "Cool",
                   "Cold", "Rule"), "Packing_Rule")

required_columns(shopping,
                 c("Shopping_Level", "Min_g",
                   "Mode_g", "Max_g"), "Shopping")

cat("必要欄位檢查：PASS\n")

# 檢查數值欄位型態

check_numeric <- function(data, columns, name) {
  for (col in columns) {
    if (!is.numeric(data[[col]])) {
      stop(paste(name, col, "必須為數值型態"))
    }
  }
}

check_numeric(item,
              c("Weight_g", "Min_g", "Max_g"), "Item_Weight")

check_numeric(luggage,
              c("Size_inch", "Weight_g", "Min_g", "Max_g"),
              "Luggage")

check_numeric(destination,
              c("Temperature_C"), "Destination")

check_numeric(packing,
              c("Hot", "Warm", "Cool", "Cold"), "Packing_Rule")

check_numeric(shopping,
              c("Min_g", "Mode_g", "Max_g"), "Shopping")

cat("數值欄位型態檢查：PASS\n")

# 檢查必要欄位缺失值

check_missing <- function(data, columns, name) {
  for (col in columns) {
    if (anyNA(data[[col]]) ||
        any(trimws(as.character(data[[col]])) == "")) {
      stop(paste(name, col, "存在缺失值"))
    }
  }
}

check_missing(item,
              c("ID", "Category", "Item", "Weight_g",
                "Min_g", "Max_g", "Unit"), "Item_Weight")

check_missing(luggage,
              c("ID", "Size_inch", "Weight_g",
                "Min_g", "Max_g"), "Luggage")

check_missing(destination,
              c("Country", "City", "Season",
                "Temperature_C", "Climate"), "Destination")

check_missing(packing,
              c("Item", "Hot", "Warm", "Cool",
                "Cold", "Rule"), "Packing_Rule")

check_missing(shopping,
              c("Shopping_Level", "Min_g",
                "Mode_g", "Max_g"), "Shopping")

cat("必要欄位缺失值檢查：PASS\n")

# 檢查必要欄位缺失值

check_missing(item,
              c("ID", "Category", "Item", "Weight_g",
                "Min_g", "Max_g", "Unit"), "Item_Weight")

check_missing(luggage,
              c("ID", "Size_inch", "Weight_g",
                "Min_g", "Max_g"), "Luggage")

check_missing(destination,
              c("Country", "City", "Season",
                "Temperature_C", "Climate"), "Destination")

check_missing(packing,
              c("Item", "Hot", "Warm", "Cool",
                "Cold", "Rule"), "Packing_Rule")

check_missing(shopping,
              c("Shopping_Level", "Min_g",
                "Mode_g", "Max_g"), "Shopping")

cat("必要欄位缺失值檢查：PASS\n")

# 建立檢查結果函數
check_result <- function(name, errors) {
  if (nrow(errors) == 0) {
    cat(name, "：PASS\n")
    return(TRUE)
  } else {
    cat(name, "：FAIL\n")
    print(errors)
    return(FALSE)
  }
}

# 1. 物品重量檢查
item_error <- subset(item,
                     is.na(Min_g) |
                       is.na(Weight_g) |
                       is.na(Max_g) |
                       Min_g <= 0 |
                       Min_g > Weight_g |
                       Weight_g > Max_g)

# 2. 行李箱重量檢查
luggage_error <- subset(luggage,
                        is.na(Min_g) |
                          is.na(Weight_g) |
                          is.na(Max_g) |
                          Min_g <= 0 |
                          Min_g > Weight_g |
                          Weight_g > Max_g)

# 3. 購物重量檢查
shopping_error <- subset(shopping,
                         is.na(Min_g) |
                           is.na(Mode_g) |
                           is.na(Max_g) |
                           Min_g < 0 |
                           Min_g > Mode_g |
                           Mode_g > Max_g)

# 4. 氣候分類檢查
destination$Expected_Climate <- ifelse(
  destination$Temperature_C >= 25, "炎熱",
  ifelse(destination$Temperature_C >= 18, "溫暖",
         ifelse(destination$Temperature_C >= 10,
                "涼爽", "寒冷"))
)

climate_error <- subset(destination,
                        is.na(Temperature_C) |
                          is.na(Climate) |
                          Climate != Expected_Climate)

# 5. 物品名稱一致性檢查
missing_item <- setdiff(item$Item, packing$Item)
extra_item <- setdiff(packing$Item, item$Item)

name_pass <- length(missing_item) == 0 &&
  length(extra_item) == 0 &&
  !anyNA(item$Item) &&
  !anyNA(packing$Item) &&
  !anyDuplicated(item$Item) &&
  !anyDuplicated(packing$Item)

# 6. 攜帶規則檢查
valid_rules <- c("Daily", "Half", "Third", "Fixed")

packing_error <- subset(packing,
                        !(Rule %in% valid_rules) |
                          !(Hot %in% 0:2) |
                          !(Warm %in% 0:2) |
                          !(Cool %in% 0:2) |
                          !(Cold %in% 0:2))

# 7. 唯一鍵檢查

id_pass <- !anyNA(item$ID) &&
  !anyDuplicated(item$ID) &&
  !anyNA(luggage$ID) &&
  !anyDuplicated(luggage$ID)

size_pass <- !anyNA(luggage$Size_inch) &&
  !anyDuplicated(luggage$Size_inch)

destination_key <- paste(destination$Country,
                         destination$City,
                         destination$Season)

destination_pass <- !anyDuplicated(destination_key) &&
  !anyNA(destination$Country) &&
  !anyNA(destination$City) &&
  !anyNA(destination$Season)

shopping_pass <- !anyNA(shopping$Shopping_Level) &&
  !anyDuplicated(shopping$Shopping_Level)

key_pass <- id_pass &&
  size_pass &&
  destination_pass &&
  shopping_pass

# 輸出檢查報告
cat("\n========== 行李資料品質檢查 ==========\n")

results <- c(
  check_result("物品重量檢查", item_error),
  check_result("行李箱重量檢查", luggage_error),
  check_result("購物重量檢查", shopping_error),
  check_result("氣候分類檢查", climate_error)
)

if (name_pass) {
  cat("物品名稱一致性檢查：PASS\n")
} else {
  cat("物品名稱一致性檢查：FAIL\n")
  print(missing_item)
  print(extra_item)
}

results <- c(
  results,
  name_pass,
  check_result("攜帶規則檢查", packing_error)
)

if (key_pass) {
  cat("唯一鍵檢查：PASS\n")
} else {
  cat("唯一鍵檢查：FAIL\n")
}

results <- c(results, key_pass)

# 最終檢查結果
cat("=====================================\n")

if (all(results)) {
  cat("最終結果：PASS\n")
  cat("七項資料邏輯檢查全部通過。\n")
} else {
  cat("最終結果：FAIL\n")
  cat("請修正錯誤資料後重新檢查。\n")
}


