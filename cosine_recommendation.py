# -*- coding: utf-8 -*-
"""
余弦相似度推荐（脚本版）

把用户需求映射成“理想房源向量”，对每套房源构建特征向量（租金/面积/单价/电梯），
在候选集内做 min-max 归一化后计算 cosine similarity，取 TopK。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity


@dataclass(frozen=True)
class Query:
    price_min: float
    price_max: float
    district: str = "全部"
    area_min: float = 0.0
    limit: int = 30


def _minmax(x: np.ndarray) -> np.ndarray:
    x = x.astype(float)
    mn = np.nanmin(x, axis=0)
    mx = np.nanmax(x, axis=0)
    den = np.where(mx == mn, 1.0, mx - mn)
    return (x - mn) / den


def recommend_cosine(df: pd.DataFrame, q: Query) -> pd.DataFrame:
    lo, hi = (min(q.price_min, q.price_max), max(q.price_min, q.price_max))
    cand = df[(df["total_price"] >= lo) & (df["total_price"] <= hi) & (df["square"] >= q.area_min)].copy()
    if q.district != "全部":
        cand = cand[cand["district"].astype(str).str.contains(q.district, na=False)].copy()

    if cand.empty:
        return cand

    # 候选特征向量
    X = cand[["total_price", "square", "unit_price", "elevator"]].to_numpy(dtype=float)
    Xn = _minmax(X)

    # 理想向量：价格取区间中点；面积取 area_min（若没填则用候选均值）；单价由两者推导；电梯偏好设为 1
    mid_price = (lo + hi) / 2.0
    mean_square = float(np.nanmean(cand["square"].to_numpy(dtype=float)))
    target_square = q.area_min if q.area_min > 0 else mean_square
    target_unit = mid_price / target_square if target_square > 0 else mid_price
    user = np.array([[mid_price, target_square, target_unit, 1.0]], dtype=float)

    user_n = _minmax(np.vstack([X, user]))[-1:, :]  # 用同一 min-max 范围归一化 user

    sims = cosine_similarity(Xn, user_n).reshape(-1)
    cand["cosine_sim"] = sims
    cand = cand.sort_values(["cosine_sim", "total_price"], ascending=[False, True]).head(q.limit)
    return cand


if __name__ == "__main__":
    df0 = pd.read_csv("zufang_data_clustered.csv", encoding="utf-8-sig")
    q = Query(price_min=1200, price_max=2000, district="洪山", area_min=30, limit=10)
    out = recommend_cosine(df0, q)
    print(out[["district", "total_price", "square", "unit_price", "cluster_name", "cosine_sim"]])

