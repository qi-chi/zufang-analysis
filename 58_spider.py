import requests
from bs4 import BeautifulSoup
import re
import pymysql
from pymysql.err import OperationalError, ProgrammingError
import time
import random

# ====================== 配置区（核对你的MySQL信息）======================
CITY = "wh"
BASE_URL = f"https://{CITY}.58.com/zufang/"

# MySQL配置（必须核对！）
MYSQL_CONFIG = {
    "host": "localhost",     # 本地填localhost，远程填IP
    "port": 3306,            # 默认3306，不用改
    "user": "root",          # 默认用户名，不用改
    #"password": "12345678", # 你的MySQL密码，务必核对
    "password": "20041223",
    "database": "spider_db", # 刚创建的数据库名
    "charset": "utf8mb4"
}

# 请求头
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Referer": "https://www.58.com/",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive"
}

# ====================== 数据库连接函数 ======================
def get_db_connection():
    """创建数据库连接"""
    try:
        conn = pymysql.connect(**MYSQL_CONFIG)
        return conn
    except OperationalError as e:
        print(f"数据库连接失败：{e}")
        print("❌ 请检查MySQL配置（用户名/密码/数据库名）是否正确！")
        return None

# ====================== 建表函数（自动创建两张关联表）=====================
def create_table():
    """创建：基础表(house_basic) + 详情表(house_detail)，自动关联"""
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        
        # 1. 创建基础表（原有字段）
        basic_sql = """
        CREATE TABLE IF NOT EXISTS house_basic (
            id INT AUTO_INCREMENT PRIMARY KEY COMMENT '房源基础ID',
            title VARCHAR(255) NOT NULL COMMENT '房源标题',
            price VARCHAR(50) COMMENT '租金（元/月）',
            room_type VARCHAR(50) COMMENT '户型',
            area VARCHAR(50) COMMENT '面积（㎡）',
            region VARCHAR(100) COMMENT '所在区域',
            address VARCHAR(255) COMMENT '详细地址',
            crawl_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '爬取时间'
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='58同城租房基础信息表';
        """
        cursor.execute(basic_sql)
        
        # 2. 创建详情表（新增字段+外键关联）
        detail_sql = """
        CREATE TABLE IF NOT EXISTS house_detail (
            id INT AUTO_INCREMENT PRIMARY KEY COMMENT '详情表ID',
            house_id INT NOT NULL COMMENT '关联基础表的ID',
            decoration VARCHAR(50) DEFAULT '未知' COMMENT '装修类型',
            orientation VARCHAR(50) DEFAULT '未知' COMMENT '房屋朝向',
            floor VARCHAR(50) DEFAULT '未知' COMMENT '楼层',
            payment VARCHAR(50) DEFAULT '未知' COMMENT '付款方式',
            house_type VARCHAR(50) DEFAULT '未知' COMMENT '房屋类型（整租/合租/公寓）',
            detail_url TEXT COMMENT '详情页链接',
            FOREIGN KEY (house_id) REFERENCES house_basic(id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='58同城租房详情信息表';
        """
        cursor.execute(detail_sql)
        
        conn.commit()
        print("✅ 自动创建：house_basic（基础表） + house_detail（详情表），已关联！")
        return True
    except Exception as e:
        print(f"创建表失败：{e}")
        return False
    finally:
        cursor.close()
        conn.close()

# ====================== 保存函数（分表保存，自动关联）=====================
def save_to_mysql(house_list):
    """先存基础表，再存详情表，保证house_id关联"""
    if not house_list:
        print("❌ 无数据可保存")
        return False
    
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        conn.autocommit(False)
        
        # 1. 保存基础数据到house_basic
        basic_sql = """
        INSERT INTO house_basic (title, price, room_type, area, region, address)
        VALUES (%s, %s, %s, %s, %s, %s);
        """
        basic_data = [
            (h["标题"], h["价格"], h["户型"], h["面积"], h["区域"], h["地址"])
            for h in house_list
        ]
        cursor.executemany(basic_sql, basic_data)
        
        # 获取基础表ID（用于关联详情表）
        last_id = cursor.lastrowid
        basic_ids = list(range(last_id, last_id + len(house_list)))
        
        # 2. 保存详情数据到house_detail
        detail_sql = """
        INSERT INTO house_detail (house_id, decoration, orientation, floor, payment, house_type, detail_url)
        VALUES (%s, %s, %s, %s, %s, %s, %s);
        """
        detail_data = [
            (basic_ids[i], 
             house_list[i]["装修"], house_list[i]["朝向"], house_list[i]["楼层"],
             house_list[i]["付款方式"], house_list[i]["房屋类型"], house_list[i]["详情链接"])
            for i in range(len(house_list))
        ]
        cursor.executemany(detail_sql, detail_data)
        
        conn.commit()
        print(f"✅ 保存成功！{len(house_list)}条基础数据 + {len(house_list)}条详情数据")
        return True
    except Exception as e:
        conn.rollback()
        print(f"❌ 保存失败：{e}")
        return False
    finally:
        cursor.close()
        conn.close()

# ====================== 详情页解析函数 ======================
def parse_detail_page(detail_url):
    """解析详情页，提取装修/朝向/楼层等信息"""
    try:
        time.sleep(random.uniform(1, 3))
        resp = requests.get(detail_url, headers=headers, timeout=15)
        resp.encoding = 'utf-8'
        soup = BeautifulSoup(resp.text, "html.parser")
        txt = soup.get_text()
        
        # 装修
        deco = '未知'
        if '精装' in txt: deco = '精装'
        elif '简装' in txt: deco = '简装'
        elif '毛坯' in txt: deco = '毛坯'
        
        # 朝向
        ori = '未知'
        for o in ['南北', '朝南', '朝北', '朝东', '朝西', '东南', '西南']:
            if o in txt:
                ori = o
                break
        
        # 楼层
        floor = re.search(r'(\d+/\d+层)|[高中低]层', txt)
        floor = floor.group() if floor else '未知'
        
        # 付款方式
        pay = '未知'
        for p in ['押一付一', '押一付三', '月付', '季付']:
            if p in txt:
                pay = p
                break
        
        # 房屋类型
        h_type = '未知'
        if '整租' in txt: h_type = '整租'
        elif '合租' in txt: h_type = '合租'
        elif '公寓' in txt: h_type = '公寓'
        
        return {
            "装修": deco, "朝向": ori, "楼层": floor,
            "付款方式": pay, "房屋类型": h_type
        }
    except Exception as e:
        print(f"❌ 解析详情页失败 {detail_url}：{e}")
        return {"装修":"未知","朝向":"未知","楼层":"未知","付款方式":"未知","房屋类型":"未知"}

# ====================== 核心爬取函数（保留你的原有逻辑）=====================
def crawl_58_rent():
    print("=== 58同城租房爬取（基础+详情分表版）===")
    # 1. 请求页面
    try:
        resp = requests.get(BASE_URL, headers=headers, timeout=15)
        resp.encoding = 'utf-8'
    except Exception as e:
        print(f"请求失败：{e}")
        return []

    # 2. 解析房源卡片
    soup = BeautifulSoup(resp.text, "html.parser")
    house_cards = soup.find_all("li", class_=["house-cell", "list-item", "item-box"])
    if not house_cards:
        items = soup.find_all(text=re.compile(r'\d+元/月'))
        house_cards = [item.parent.parent for item in items if item.parent]

    print(f"✅ 找到 {len(house_cards)} 个房源卡片")

    # 3. 武汉区域匹配字典（保留你的配置）
    WUHAN_REGIONS = {
         # 核心区
        '洪山': [ '洪山', 'hongshan', '光谷', '鲁巷', '关山', '卓刀泉', '虎泉', '街道口', '广埠屯',
        '南湖', '白沙洲', '张家湾', '光谷广场', '杨家湾', '光谷六路', '光谷东',
        '驿山高尔夫', '华为创新天地', '光谷五路', '大悦城', '小米科技园', '金山',
        '生物城', '创新天地', '光谷五六路', '国采', '沃德', '华翔', '光谷E城',
        '清江山水', '软件园', '光谷天地', '武大慧园', '光谷科技港', '徐东', '汪家墩',
        '马房山', '理工大', '鸿福花园', '狮城名居', '泛悦城', '雄楚一号', '季佳荟',
        '万科中心', '光霞', '省妇幼', '龙湖天街', '张家湾'],

        '武昌': ['武昌', 'wuchang', '司门口', '积玉桥', '徐东', '中北路', '水果湖', '首义',
        '南湖花园', '三角路', '徐家棚', '万象城', '滨江天街', '漫时区', '复兴路',
        '烽火村', '音乐学院', '人民医院', '奥山世纪城', '余家头', '理工大学',
        '胭脂路', '粮道街', '绿地', '积玉桥', '武泰闸', '中南SOHO', '杨园'],

        '江岸': ['江岸', 'jiang\'an', '江汉路', '大智路', '西马路', '三阳路', '二七', '后湖',
        '百步亭', '竹叶山', '汉口火车站', '江宸天街', '梦湖香郡', '二中', '十六中',
        '德润大厦', '景兰苑', '循礼门', '水塔街', '汉口花园'],

        '江汉': ['江汉', 'jianghan', '武广', '新华路', '唐家墩', '万松园', '西北湖', '菱角湖',
        '泛海国际', '范湖', 'ICC', '武汉商务', '华发中城', '建设大道', '新华医院',
        '三眼桥', '天下晶立方', '香河公寓'],
        
        '硚口': [ '硚口', 'qiaokou', '宗关', '古田', '汉西', '武胜路', '宝丰', '古田一路',
        '古田二路', '凯德西城', '凯德广场', '江城壹号', '第四医院', '汇丰企业',
        '宜家荟聚', '蓝焰物流', '崇仁路', '汉正街', '蓝光林肯公园'],

        '汉阳': ['汉阳', 'hanyang', '钟家村', '王家湾', '七里庙', '四新', '沌口', '郭茨口',
        '摩尔城', '人信汇', '万科未来中心', '方圆荟', '四新大道', '陶家岭',
        '欧亚达奥特莱斯', '汉阳火车站', '汉阳大道', '马鹦路', '汉商银座', '希尔顿',
        '世茂锦绣长江', '远洋国际中心', '21世纪购物广场', '拦江路', '第五人民医院',
        '远洋里', '碧桂园泰富城', '华中智谷', '永旺', '中交城', '山姆', '亚心医院',
        '永旺梦乐城', '泰康同济', '江城大道', '经开万达', '东合中心', '体育中心',
        '东风公司', '绿岛花园', '枫树一路', '叠翠园', '汽车梦工厂', '后官湖大道',
        '东风高架', '摩根空间', '孟家铺', '苏泊尔', '万通工业园', '黄金口', '岚图',
        '黄金口汽配城', '前进村', '江腾广场', '万福国际广场', '建港', '国博',
        '新城阳光国际广场', '泰富城', '金色港湾MIMI空间'],

        '青山': ['青山', 'qingshan', '红钢城', '建设二路', '和平大道', '武钢', '青山江滩',
        '武商奥莱', '武钢三中', '武东金桂园'],

        # 远城区
        '江夏': [ '江夏', 'jiangxia', '藏龙岛', '庙山', '纸坊', '大花岭', '金融港', '流芳',
        '佛祖岭', '江夏永旺', '江夏客厅', '谭鑫培公园', '联投广场', '江夏区第一医院',
        '汤逊湖社区','汤逊湖', '汤逊湖学校', '华师一', '枫叶国际学校', '科技港', '物联港'],
        '东西湖': ['东西湖', 'dongxihu', '吴家山', '金银湖', '常青花园', '将军路', '五环',
        '东吴职校', '三中', '中百', '宏图大道', '武汉客厅', '极地世界', '翠堤春晓',
        '祥生君城', '远洋世界', '傅友'],
        '黄陂': ['黄陂', 'huangpi', '盘龙城', '横店', '汉口北', '前川', '恒大名都',
        '名流人和天地', '金凤东城', '武丰佳园'],
        '蔡甸': ['蔡甸', 'caidian', '中法生态城', '奓山', '常福商务广场', '颐禾郡'],
        '新洲': ['新洲', 'xinzhou', '阳逻', '新力金沙湾'],
        '汉南': ['汉南', 'hannan', '新长江香榭澜溪'],
        '东湖高新': ['九峰', '光谷生物城', '联创未来中心', '小米', '金山', '沃德中心', '华翔中心']
    }

    # 4. 解析每个房源
    house_list = []
    for i, card in enumerate(house_cards[:100]):  # 爬前xx条，避免过快
        try:
            text = card.get_text().strip().lower()
            text = re.sub(r'\n+|\s+', ' ', text)
            
            # 面积提取
            area_match = re.search(r'(\d+)室\s+(\d+(\.\d+)?)\s+m[²2]', text)
            if area_match:
                area = f"{area_match.group(2)}㎡"
            else:
                area_match_fallback = re.search(r'(\d+)室\s*(\d+(\.\d+)?)\s*[m㎡平方]+', text)
                if area_match_fallback:
                    area = f"{area_match_fallback.group(2)}㎡"
                else:
                    area = "未知"

            # 区域提取
            region = "未知区域"
            for main_region, keywords in WUHAN_REGIONS.items():
                for keyword in keywords:
                    if keyword.lower() in text:
                        region = main_region
                        break
                if region != "未知区域":
                    break
            
            # 价格/户型/标题
            price = re.search(r'(\d+)元/月', text).group(1)+'元/月' if re.search(r'(\d+)元/月', text) else "未知"
            room_type = re.search(r'(\d+)室', text).group() if re.search(r'(\d+)室', text) else "未知"
            title = re.sub(r'安选|广告', '', card.get_text().strip()).strip()[:50]
            address = f"{region}-{title[:20]}" if region != "未知区域" else "未知地址"
            
            # 详情页链接
            detail_link = card.find("a", href=True)
            detail_url = detail_link['href'] if detail_link else ""
            if detail_url and not detail_url.startswith("http"):
                detail_url = f"https://{CITY}.58.com{detail_url}"
            
            # 解析详情页
            detail_info = parse_detail_page(detail_url) if detail_url else {"装修":"未知","朝向":"未知","楼层":"未知","付款方式":"未知","房屋类型":"未知"}
            
            # 整合数据
            if price != "未知" and title != "":
                house_info = {
                    "标题": title, "价格": price, "户型": room_type, "面积": area,
                    "区域": region, "地址": address, "装修": detail_info["装修"],
                    "朝向": detail_info["朝向"], "楼层": detail_info["楼层"],
                    "付款方式": detail_info["付款方式"], "房屋类型": detail_info["房屋类型"],
                    "详情链接": detail_url
                }
                house_list.append(house_info)
                # 打印结果
                #print(f"\n【有效房源{i+1}】")
                # print(f"标题：{title} | 价格：{price} | 户型：{room_type} | 面积：{area}")
                # print(f"区域：{region} | 装修：{detail_info['装修']} | 朝向：{detail_info['朝向']}")
                # print(f"楼层：{detail_info['楼层']} | 付款：{detail_info['付款方式']} | 类型：{detail_info['房屋类型']}")
        
        except Exception as e:
            print(f"解析第{i+1}条失败：{e}")
            continue

    return house_list

# ====================== 主程序（一键运行）=====================
if __name__ == "__main__":
    # 1. 自动创建两张关联表
    create_table()
    
    # 2. 爬取数据（基础+详情）
    rent_data = crawl_58_rent()
    
    # 3. 统计+保存
    print(f"\n=== 爬取完成 ===")
    print(f"总计有效房源：{len(rent_data)} 条")
    
    if rent_data:
        save_to_mysql(rent_data)
    else:
        print("❌ 无有效数据可保存")