from model import predict_luggage

prediction = predict_luggage(
    country="日本",
    season="冬天",
    days=7,
    size=28,
    shopping_level="少量購物",
    weight_limit=23
)


print("出國標準差：", prediction["departure_sd"])
print("回國標準差：", prediction["return_sd"])