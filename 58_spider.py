import requests
from bs4 import BeautifulSoup
import re
import pymysql
from pymysql.err import OperationalError, ProgrammingError

# ====================== 配置区（核对你的信息）======================
CITY = "wh"
BASE_URL = f"https://{CITY}.58.com/zufang/"

# MySQL配置
MYSQL_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "12345678",
    "database": "spider_db",
    "charset": "utf8mb4"
}
TABLE_NAME = "rent_info"  # 你的表名

# 请求头
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9",
}

# ====================== 数据库操作函数 ======================
def get_db_connection():
    """创建数据库连接"""
    try:
        conn = pymysql.connect(**MYSQL_CONFIG)
        return conn
    except OperationalError as e:
        print(f"数据库连接失败：{e}")
        return None

def create_table():
    """创建租房数据表"""
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        create_sql = f"""
        CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
            id INT AUTO_INCREMENT PRIMARY KEY COMMENT '自增ID',
            title VARCHAR(255) NOT NULL COMMENT '房源标题',
            price VARCHAR(50) COMMENT '租金（元/月）',
            room_type VARCHAR(50) COMMENT '户型',
            area VARCHAR(50) COMMENT '面积（㎡）',
            region VARCHAR(100) COMMENT '所在区域',
            address VARCHAR(255) COMMENT '详细地址',
            crawl_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '爬取时间'
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='58同城租房信息表';
        """
        cursor.execute(create_sql)
        conn.commit()
        print("✅ 数据表创建/检查完成")
        return True
    except ProgrammingError as e:
        print(f"创建表失败：{e}")
        return False
    finally:
        cursor.close()
        conn.close()

def save_to_mysql(house_list):
    """批量保存数据到MySQL（优化版）"""
    if not house_list:
        print("❌ 无数据可保存")
        return False
    
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        conn.autocommit(False)  # 关闭自动提交，批量提交
        
        insert_sql = f"""
        INSERT INTO {TABLE_NAME} (title, price, room_type, area, region, address)
        VALUES (%s, %s, %s, %s, %s, %s);
        """
        data = [
            (
                house["标题"], house["价格"], house["户型"],
                house["面积"], house["区域"], house["地址"]
            )
            for house in house_list
        ]
        
        # 批量插入
        cursor.executemany(insert_sql, data)
        conn.commit()
        print(f"✅ 成功保存 {cursor.rowcount} 条数据到数据库")
        return True
    except Exception as e:
        conn.rollback()
        print(f"❌ 保存数据失败：{e}")
        return False
    finally:
        cursor.close()
        conn.close()

# ====================== 核心爬取+精准提取（区域+面积）=====================
def crawl_58_rent():
    print("=== 58同城租房数据爬取（精准区域+面积版）===")
    # 1. 请求页面
    try:
        resp = requests.get(BASE_URL, headers=headers, timeout=15)
        resp.encoding = 'utf-8'  # 强制UTF8编码
    except Exception as e:
        print(f"请求失败：{e}")
        return []

    # 2. 解析页面
    soup = BeautifulSoup(resp.text, "html.parser")
    house_cards = soup.find_all("li", class_="house-cell")
    if not house_cards:
        house_cards = soup.find_all("li", class_="house-item")
    
    print(f"✅ 找到 {len(house_cards)} 个房源卡片")

    # 3. 精准解析（重点修复区域+面积）
    house_list = []
    # 武汉区域匹配字典（覆盖：全称/简写/拼音/地标）
    WUHAN_REGIONS = {
        # 核心区
        '洪山': ['洪山', 'hongshan', '光谷', '鲁巷', '关山', '卓刀泉', '虎泉', '街道口', '广埠屯', '南湖', '白沙洲', '张家湾', '光谷广场', '杨家湾', '光谷六路', '光谷东', '驿山高尔夫', '华为创新天地'],
        '武昌': ['武昌', 'wuchang', '司门口', '积玉桥', '徐东', '中北路', '水果湖', '首义', '南湖花园', '三角路', '徐家棚', '万象城', '滨江天街', '漫时区', '复兴路', '烽火村', '音乐学院', '人民医院'],
        '江岸': ['江岸', 'jiang\'an', '江汉路', '大智路', '三阳路', '二七', '后湖', '百步亭', '竹叶山'],
        '江汉': ['江汉', 'jianghan', '武广', '新华路', '唐家墩', '万松园', '西北湖', '菱角湖'],
        '硚口': ['硚口', 'qiaokou', '宗关', '古田', '汉西', '武胜路', '宝丰', '古田一路', '古田二路', '凯德西城', '凯德广场', '江城壹号', '第四医院', '汇丰企业', '宜家荟聚', '蓝焰物流'],
        '汉阳': ['汉阳', 'hanyang', '钟家村', '王家湾', '七里庙', '四新', '沌口', '郭茨口', '摩尔城', '人信汇', '万科未来中心', '方圆荟', '四新大道', '陶家岭', '欧亚达奥特莱斯', '汉阳火车站', '汉阳大道'],
        '青山': ['青山', 'qingshan', '红钢城', '建设二路', '和平大道', '武钢', '青山江滩', '武商奥莱', '武钢三中'],
        # 远城区
        '江夏': ['江夏', 'jiangxia', '藏龙岛', '庙山', '纸坊', '大花岭', '金融港', '流芳', '佛祖岭', '江夏永旺', '江夏客厅', '星悦广场', '汇金中心', '富士康', '联想', '天马', '中建文华广场', '龙湖紫都城'],
        '东西湖': ['东西湖', 'dongxihu', '吴家山', '金银湖', '常青花园', '将军路', '五环', '东吴职校', '三中', '中百'],
        '黄陂': ['黄陂', 'huangpi', '盘龙城', '横店', '汉口北', '前川'],
        '蔡甸': ['蔡甸', 'caidian', '中法生态城', '奓山'],
        '新洲': ['新洲', 'xinzhou', '阳逻'],
        '汉南': ['汉南', 'hannan'],
        # 经开区（沌口）
        '汉阳': ['经开万达', '东合中心', '东软软件园', '车谷协和', '华中智谷', '中交城', '儿童医院', '山姆', '永旺亚心', '枫树一路', '汽车梦工厂']
    }

    for i, card in enumerate(house_cards[:20]):  # 解析前20条
        try:
            # 提取并清理卡片文本（转小写，方便拼音匹配）
            text = card.get_text().strip().lower()
            text = re.sub(r'\n+', ' ', text)  # 换行换空格
            text = re.sub(r'\s+', ' ', text)   # 多空格换单空格
            
            # -------- 终极精准面积提取 --------
            area_match = re.search(r'(\d+)室\s+(\d+(\.\d+)?)\s+m[²2]', text)
            if area_match:
                area = f"{area_match.group(2)}㎡"
            else:
                area_match_fallback = re.search(r'(\d+)室\s*(\d+(\.\d+)?)\s*[m㎡平方]+', text)
                if area_match_fallback:
                    area = f"{area_match_fallback.group(2)}㎡"
                else:
                    area = "未知"
            
            # -------- 终极精准区域提取（核心修复） --------
            region = "未知区域"
            # 遍历所有区域，只要文本包含该区域的任意关键词，就匹配成功
            for main_region, keywords in WUHAN_REGIONS.items():
                for keyword in keywords:
                    if keyword.lower() in text:  # 忽略大小写
                        region = main_region
                        break
                if region != "未知区域":
                    break
            
            # 提取价格
            price_match = re.search(r'(\d+)元/月', text)
            price = f"{price_match.group(1)}元/月" if price_match else "未知"
            
            # 提取户型
            room_match = re.search(r'(\d+)室', text)
            room_type = f"{room_match.group(1)}室" if room_match else "未知"
            
            # 提取标题（恢复原大小写，清理冗余）
            original_text = card.get_text().strip()
            title = re.sub(r'安选|广告', '', original_text).strip()
            title = title[:50] if len(title) > 50 else title
            
            # 提取地址（用区域+标题前半段，更精准）
            address = f"{region}-{title[:20]}" if region != "未知区域" else "未知地址"
            
            # 过滤有效数据并保存
            if price != "未知" and title != "":
                house_info = {
                    "标题": title,
                    "价格": price,
                    "户型": room_type,
                    "面积": area,
                    "区域": region,  # 现在几乎不会是未知
                    "地址": address
                }
                house_list.append(house_info)
                print(f"\n【有效房源{i+1}】")
                print(f"标题：{house_info['标题']}")
                print(f"价格：{house_info['价格']}")
                print(f"户型：{house_info['户型']}")
                print(f"面积：{house_info['面积']}")
                print(f"区域：{house_info['区域']}")  # 重点：现在会显示具体区域
                print(f"地址：{house_info['地址']}")

        except Exception as e:
            print(f"解析第{i+1}条失败：{e}")
            continue

    return house_list

# ====================== 主程序 ======================
if __name__ == "__main__":
    # 1. 创建数据表
    create_table()
    
    # 2. 爬取数据（精准区域+面积版）
    rent_data = crawl_58_rent()
    
    # 3. 统计结果
    print(f"\n=== 爬取完成 ===")
    print(f"总计解析出 {len(rent_data)} 条有效房源数据")
    
    # 4. 保存到数据库
    if rent_data:
        save_to_mysql(rent_data)
    else:
        print("❌ 无有效数据可保存")