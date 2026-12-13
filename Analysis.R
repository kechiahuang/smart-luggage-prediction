options(repos = c(CRAN = "https://cloud.r-project.org"))
options(device = "pdf")
options(bitmapType = "cairo")
install.packages("readxl")

library(readxl)

file <- "Luggage_Data.xlsx"

excel_sheets(file)

item <- read_excel(file, sheet = "Item_Weight")
luggage <- read_excel(file, sheet = "Luggage")
destination <- read_excel(file, sheet = "Destination")
packing <- read_excel(file, sheet = "Packing_Rule")
shopping <- read_excel(file, sheet = "Shopping")

nrow(item)
nrow(luggage)
nrow(destination)
nrow(packing)
nrow(shopping)

names(item)
names(luggage)
names(destination)
names(packing)
names(shopping)

item_error <- subset(item,
                     is.na(Min_g) |
                       is.na(Weight_g) |
                       is.na(Max_g) |
                       Min_g <= 0 |
                       Min_g > Weight_g |
                       Weight_g > Max_g)


item_error

if (nrow(item_error) == 0) {
  print("物品重量資料檢查通過")
} else {
  print("物品重量資料有誤")
  print(item_error)
}

luggage_error <- subset(luggage,
                        is.na(Min_g) |
                          is.na(Weight_g) |
                          is.na(Max_g) |
                          Min_g <= 0 |
                          Min_g > Weight_g |
                          Weight_g > Max_g)

if (nrow(luggage_error) == 0) {
  print("行李箱重量資料檢查通過")
} else {
  print("行李箱重量資料有誤")
  print(luggage_error)
}

shopping_error <- subset(shopping,
                         is.na(Min_g) |
                           is.na(Mode_g) |
                           is.na(Max_g) |
                           Min_g < 0 |
                           Min_g > Mode_g |
                           Mode_g > Max_g)

if (nrow(shopping_error) == 0) {
  print("購物重量資料檢查通過")
} else {
  print("購物重量資料有誤")
  print(shopping_error)
}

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

if (nrow(climate_error) == 0) {
  print("氣候分類資料檢查通過")
} else {
  print("氣候分類資料有誤")
  print(climate_error)
}

missing_item <- setdiff(item$Item, packing$Item)

extra_item <- setdiff(packing$Item, item$Item)

if (length(missing_item) == 0 &
    length(extra_item) == 0 &
    !anyDuplicated(item$Item) &
    !anyDuplicated(packing$Item)) {
  print("物品名稱一致性檢查通過")
} else {
  print("物品名稱不一致或重複")
  print(missing_item)
  print(extra_item)
}

valid_rules <- c("Daily", "Half", "Third", "Fixed")

packing_error <- subset(packing,
                        !(Rule %in% valid_rules) |
                          !(Hot %in% 0:2) |
                          !(Warm %in% 0:2) |
                          !(Cool %in% 0:2) |
                          !(Cold %in% 0:2))

if (nrow(packing_error) == 0) {
  print("攜帶規則檢查通過")
} else {
  print("攜帶規則資料有誤")
  print(packing_error)
}

item$Mean_g <- (item$Min_g +
                  item$Weight_g +
                  item$Max_g) / 3

if (interactive()) View(item)

item$Mean_g <- (item$Min_g +
                  item$Weight_g +
                  item$Max_g) / 3

if (interactive()) View(item)

item$Var_g2 <- (
  item$Min_g^2 +
    item$Weight_g^2 +
    item$Max_g^2 -
    item$Min_g * item$Weight_g -
    item$Min_g * item$Max_g -
    item$Weight_g * item$Max_g
) / 18

item$SD_g <- sqrt(item$Var_g2)

if (interactive()) View(item)

item[, c("Item", "Mean_g", "Var_g2", "SD_g")]

library(ggplot2)

a <- item$Min_g[1]
b <- item$Weight_g[1]
c <- item$Max_g[1]

x <- seq(a, c, length.out = 1000)

y <- ifelse(
  x <= b,
  2 * (x - a) / ((c - a) * (b - a)),
  2 * (c - x) / ((c - a) * (c - b))
)

mydata <- data.frame(x, y)

ggplot(mydata, aes(x = x, y = y)) +
  geom_area(fill = "skyblue", alpha = 0.4) +
  geom_line(color = "steelblue", linewidth = 1) +
  geom_vline(xintercept = b,
             linetype = "dashed",
             color = "red") +
  labs(title = "夏天的衣服重量分布",
       x = "重量 (g)",
       y = "機率密度") +
  theme_bw()

all_data <- data.frame()

for (i in 1:nrow(item)) {
  
  a <- item$Min_g[i]
  b <- item$Weight_g[i]
  c <- item$Max_g[i]
  
  x <- seq(a, c, length.out = 1000)
  
  y <- ifelse(
    x <= b,
    2 * (x - a) / ((c - a) * (b - a)),
    2 * (c - x) / ((c - a) * (c - b))
  )
  
  temp <- data.frame(
    x = x,
    y = y,
    Item = item$Item[i]
  )
  
  all_data <- rbind(all_data, temp)
}

all_data$Item <- factor(
  all_data$Item,
  levels = item$Item
)

p1 <- ggplot(all_data, aes(x = x, y = y)) +
  geom_area(fill = "skyblue", alpha = 0.4) +
  geom_line(color = "steelblue") +
  facet_wrap(~Item, scales = "free", ncol = 4) +
  labs(title = "各類行李物品重量三角分配",
       x = "重量 (g)",
       y = "機率密度") +
  theme_bw()

p1

dir.create("figures", showWarnings = FALSE)

ggsave(
  "figures/triangular_distribution.png",
  plot = p1,
  width = 14,
  height = 12,
  dpi = 300
)

p2 <- ggplot(item,
             aes(x = reorder(Item, SD_g),
                 y = SD_g,
                 fill = Category)) +
  geom_col() +
  coord_flip() +
  labs(title = "各類行李物品重量不確定性比較",
       x = "物品名稱",
       y = "標準差 (g)",
       fill = "物品類別") +
  theme_bw()

p2

item_rank <- item[order(item$SD_g,
                        decreasing = TRUE), ]

head(item_rank[, c("Item", "Mean_g", "SD_g")], 5)

ggsave(
  "figures/weight_uncertainty.png",
  plot = p2,
  width = 10,
  height = 8,
  dpi = 300
)

# 期望值
luggage$Mean_g <- (
  luggage$Min_g +
    luggage$Weight_g +
    luggage$Max_g
) / 3

# 變異數
luggage$Var_g2 <- (
  luggage$Min_g^2 +
    luggage$Weight_g^2 +
    luggage$Max_g^2 -
    luggage$Min_g * luggage$Weight_g -
    luggage$Min_g * luggage$Max_g -
    luggage$Weight_g * luggage$Max_g
) / 18

# 標準差
luggage$SD_g <- sqrt(luggage$Var_g2)

if (interactive()) View(luggage)

# 期望值
shopping$Mean_g <- (
  shopping$Min_g +
    shopping$Mode_g +
    shopping$Max_g
) / 3

# 變異數
shopping$Var_g2 <- (
  shopping$Min_g^2 +
    shopping$Mode_g^2 +
    shopping$Max_g^2 -
    shopping$Min_g * shopping$Mode_g -
    shopping$Min_g * shopping$Max_g -
    shopping$Mode_g * shopping$Max_g
) / 18

# 標準差
shopping$SD_g <- sqrt(shopping$Var_g2)

if (interactive()) View(shopping)

country <- "日本"
season <- "冬天"
days <- 7
size <- 28
shopping_level <- "少量購物"
weight_limit <- 23

selected_destination <- subset(
  destination,
  Country == country & Season == season
)

print(selected_destination)

climate <- selected_destination$Climate

print(climate)

climate_column <- switch(
  climate,
  "炎熱" = "Hot",
  "溫暖" = "Warm",
  "涼爽" = "Cool",
  "寒冷" = "Cold"
)

print(climate_column)

packing$Multiplier <- packing[[climate_column]]

if (interactive()) View(packing)

packing$Base_Qty <- ifelse(
  packing$Rule == "Daily",max(0, days - 1),
  ifelse(packing$Rule == "Half", ceiling(days / 2),
         ifelse(packing$Rule == "Third", ceiling(days / 3),
                1))
)

packing$Quantity <- packing$Base_Qty *
  packing$Multiplier

if (interactive()) View(packing)

packing_list <- subset(packing, Quantity > 0)

packing_list[, c("Item", "Rule", "Quantity")]

packing_result <- merge(
  item,
  packing,
  by = "Item"
)

if (interactive()) View(packing_result)

packing_result$Total_Mean_g <-
  packing_result$Mean_g *
  packing_result$Quantity

packing_result$Baseline_g <-
  packing_result$Weight_g *
  packing_result$Quantity

packing_result[, c(
  "Item",
  "Quantity",
  "Weight_g",
  "Mean_g",
  "Baseline_g",
  "Total_Mean_g"
)]

item_baseline <- sum(packing_result$Baseline_g) / 1000

item_mean <- sum(packing_result$Total_Mean_g) / 1000

print(item_baseline)
print(item_mean)

selected_luggage <- subset(
  luggage,
  Size_inch == size
)

luggage_baseline <- selected_luggage$Weight_g / 1000
luggage_mean <- selected_luggage$Mean_g / 1000

print(luggage_baseline)
print(luggage_mean)

selected_shopping <- subset(
  shopping,
  Shopping_Level == shopping_level
)

shopping_baseline <- selected_shopping$Mode_g / 1000
shopping_mean <- selected_shopping$Mean_g / 1000

print(shopping_baseline)
print(shopping_mean)

departure_baseline <- item_baseline + luggage_baseline

departure_mean <- item_mean + luggage_mean

return_baseline <- departure_baseline + shopping_baseline

return_mean <- departure_mean + shopping_mean

weight_result <- data.frame(
  Stage = c("出國", "回國"),
  Baseline_kg = c(departure_baseline,
                  return_baseline),
  Expected_kg = c(departure_mean,
                  return_mean)
)

print(weight_result)

weight_result$Remaining_kg <-
  weight_limit - weight_result$Expected_kg

if (interactive()) View(weight_result)

packing_result$Total_Var_g2 <-
  packing_result$Quantity *
  packing_result$Var_g2

item_var <- sum(packing_result$Total_Var_g2)

luggage_var <- selected_luggage$Var_g2

shopping_var <- selected_shopping$Var_g2

departure_var <- item_var + luggage_var

return_var <- departure_var + shopping_var

departure_sd <- sqrt(departure_var) / 1000

return_sd <- sqrt(return_var) / 1000

print(departure_sd)
print(return_sd)

weight_result$Variance_kg2 <- c(
  departure_var,
  return_var
) / 1000000

weight_result$SD_kg <- c(
  departure_sd,
  return_sd
)

if (interactive()) View(weight_result)

compare_data <- data.frame(
  Stage = rep(weight_result$Stage, 2),
  Model = rep(c("固定重量模型", "三角分配模型"),
              each = 2),
  Weight_kg = c(weight_result$Baseline_kg,
                weight_result$Expected_kg)
)

if (interactive()) View(compare_data)

p3 <- ggplot(compare_data,
             aes(x = Stage,
                 y = Weight_kg,
                 fill = Model)) +
  geom_col(position = "dodge") +
  geom_text(
    aes(label = round(Weight_kg, 2)),
    position = position_dodge(width = 0.9),
    vjust = -0.5
  ) +
  geom_hline(yintercept = weight_limit,
             linetype = "dashed",
             color = "red") +
  scale_fill_manual(values = c("skyblue", "orange")) +
  labs(title = "固定重量模型與三角分配模型比較",
       subtitle = paste(country, season, days, "天"),
       x = "旅遊階段",
       y = "預測重量 (kg)",
       fill = "預測模型") +
  theme_bw()

p3

ggsave(
  "figures/model_comparison.png",
  plot = p3,
  width = 10,
  height = 6,
  dpi = 300
)

weight_result$Difference_kg <-
  weight_result$Expected_kg -
  weight_result$Baseline_kg

if (interactive()) View(weight_result)

dir.create("output", showWarnings = FALSE)

# 輸出物品統計資料
write.csv(item,
          "output/item_statistics.csv",
          row.names = FALSE)

# 輸出行李箱統計資料
write.csv(luggage,
          "output/luggage_statistics.csv",
          row.names = FALSE)

# 輸出購物統計資料
write.csv(shopping,
          "output/shopping_statistics.csv",
          row.names = FALSE)

# 輸出目的地氣候資料
write.csv(destination,
          "output/destination.csv",
          row.names = FALSE)

# 輸出原始攜帶規則
write.csv(packing[, c("Item", "Hot", "Warm",
                      "Cool", "Cold", "Rule")],
          "output/packing_rules.csv",
          row.names = FALSE)

# 輸出本次行李清單
write.csv(packing_result,
          "output/packing_result.csv",
          row.names = FALSE)

# 輸出本次重量預測結果
write.csv(weight_result,
          "output/weight_result.csv",
          row.names = FALSE)





















