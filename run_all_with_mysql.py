# -*- coding: utf-8 -*-
"""
一键运行全流程（带MySQL版）：
58爬虫 → MySQL存储 → 导出CSV → 数据清洗 → 特征工程 → K-Means聚类 → 可视化
"""
import subprocess
import sys

def run_script(script_name):
    """运行指定的Python脚本"""
    print(f"\n========== 开始运行 {script_name} ==========")
    result = subprocess.run([sys.executable, script_name], capture_output=True, text=True)
    # 打印运行日志
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(f"❌ {script_name} 运行出错：{result.stderr}")
    print(f"========== 结束运行 {script_name} ==========\n")

# 1. 运行58爬虫（爬取数据到MySQL）
run_script("58_spider.py")

# 2. 从MySQL导出CSV（适配现有项目）
run_script("mysql_to_csv.py")

# 3. 运行数据清洗
run_script("data_cleaning.py")

# 4. 运行特征工程（原代码不变，复用！）
run_script("feature_engineering.py")

# 5. 运行K-Means聚类（原代码不变，复用！）
run_script("kmeans_clustering.py")

# 6. 运行基础可视化（原代码不变，复用！）
# run_script("visualization.py")

# 7. 运行进阶可视化（原代码不变，复用！）
run_script("advanced_visualization.py")

print("🎉 全流程运行完成！可启动Streamlit前端查看58同城数据的聚类结果")