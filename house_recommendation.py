# -*- coding: utf-8 -*-
import pandas as pd

# 读取聚类结果数据
df_clustered = pd.read_csv("zufang_data_clustered.csv", encoding="utf-8-sig")

# ================= 新增：先查看数据集的数值范围（适配你的数据） =================
print("🔍 数据集核心数值范围（帮你调整用户需求）：")
print(f"总价范围：{df_clustered['total_price'].min()} ~ {df_clustered['total_price'].max()} 万元")
print(f"面积范围：{df_clustered['square'].min()} ~ {df_clustered['square'].max()} ㎡")
print(f"主要区域：{df_clustered['district'].value_counts().head(5).index.tolist()}")
print("-" * 50)

def recommend_houses(user_requirement):
    """
    基于聚类的房源推荐（适配你的数据集）
    user_requirement：字典，示例：{"price_max": 500, "area_min": 30, "district": "朝阳"}
    """
    # 1. 宽松过滤：包含模糊匹配（比如"朝阳"匹配"朝阳区"/"朝阳门"）
    filter_condition = (
        (df_clustered["total_price"] <= user_requirement["price_max"]) &
        (df_clustered["square"] >= user_requirement["area_min"]) &
        (df_clustered["district"].str.contains(user_requirement["district"], na=False))
    )
    filtered_houses = df_clustered[filter_condition]
    
    if len(filtered_houses) == 0:
        # 无匹配时，放宽条件：只按区域匹配
        filtered_houses = df_clustered[df_clustered["district"].str.contains(user_requirement["district"], na=False)]
        if len(filtered_houses) == 0:
            # 仍无匹配时，推荐数量最多的聚类房源
            top_cluster = df_clustered["cluster_label"].value_counts().index[0]
            filtered_houses = df_clustered[df_clustered["cluster_label"] == top_cluster]
            return f"⚠️ 无完全匹配房源，推荐主流聚类（{top_cluster}类）的房源：\n" + \
                   filtered_houses[["district", "total_price", "square", "size", "elevator"]].head(5).to_string()
    
    # 2. 取这些房源的主流聚类标签
    top_cluster = filtered_houses["cluster_label"].value_counts().index[0]
    
    # 3. 推荐同聚类的优质房源（前5条）
    recommended = df_clustered[df_clustered["cluster_label"] == top_cluster].head(5)
    
    return "✅ 为你推荐匹配的房源：\n" + \
           recommended[["district", "total_price", "square", "size", "elevator"]].to_string()

# ================= 修改用户需求（适配你的数据集） =================
# 先看上面打印的数值范围，再调整需求（比如总价放宽到500万，面积放宽到30㎡）
user_req = {
    "price_max": 500,   # 总价≤500万（根据你的数据集调整）
    "area_min": 30,     # 面积≥30㎡
    "district": "朝阳"  # 区域包含"朝阳"（模糊匹配）
}
recommendation = recommend_houses(user_req)

print("🔍 基于聚类的房源推荐：")
print(recommendation)