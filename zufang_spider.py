import pandas as pd

# 读取你下载的 CSV 文件（指定正确编码）
df = pd.read_csv("zufang_data.csv", encoding="utf-8")

print("✅ 成功加载真实租房数据！")
print(f"📊 数据规模：{df.shape[0]} 行，{df.shape[1]} 列")
print("\n🔍 正常数据预览：")
print(df[["id", "total_price", "unit_price", "square", "size", "district"]].head())