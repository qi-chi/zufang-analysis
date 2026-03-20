# -*- coding: utf-8 -*-
"""
武汉地标数据库
用于将用户提到的地标（如高校、商圈、地铁站）映射到对应的行政区域
"""
from typing import Optional, List, Dict, Any

LANDMARKS: Dict[str, Dict[str, Dict[str, Any]]] = {
    "universities": {
        "武汉大学": {"district": "武昌", "aliases": ["武大", "武汉大学", "whu"], "nearby": ["珞珈山", "广埠屯", "街道口"]},
        "华中科技大学": {"district": "洪山", "aliases": ["华科", "华中科大", "hust", "喻家山"], "nearby": ["关山口", "光谷"]},
        "武汉理工大学": {"district": "洪山", "aliases": ["武理工", "whut", "武汉工大"], "nearby": ["马房山", "南湖", "雄楚大道"]},
        "华中师范大学": {"district": "洪山", "aliases": ["华师", "华中师大", "ccnu"], "nearby": ["桂子山", "广埠屯", "虎泉"]},
        "华中农业大学": {"district": "洪山", "aliases": ["华农", "华中农大"], "nearby": ["狮子山", "南湖"]},
        "中南财经政法大学": {"district": "洪山", "aliases": ["中南财大", "财大"], "nearby": ["南湖", "茶山刘"]},
        "中南民族大学": {"district": "洪山", "aliases": ["民大", "中南民大"], "nearby": ["光谷", "民族大道"]},
        "中国地质大学": {"district": "洪山", "aliases": ["地大", "武汉地大"], "nearby": ["鲁磨路", "光谷"]},
        "武汉科技大学": {"district": "青山", "aliases": ["武科大"], "nearby": ["红钢城"]},
        "湖北大学": {"district": "武昌", "aliases": ["湖大"], "nearby": ["友谊大道", "沙湖"]},
        "江汉大学": {"district": "汉阳", "aliases": ["江大"], "nearby": ["三角湖", "沌口"]},
        "武汉工程大学": {"district": "江夏", "aliases": ["武工大", "工程大"], "nearby": ["流芳", "光谷"]},
        "湖北工业大学": {"district": "洪山", "aliases": ["湖工大"], "nearby": ["南湖", "李家墩"]},
        "武汉纺织大学": {"district": "江夏", "aliases": ["纺大"], "nearby": ["阳光大道", "藏龙岛"]},
        "湖北经济学院": {"district": "江夏", "aliases": ["湖经"], "nearby": ["藏龙岛", "汤逊湖"]},
    },
    "business_districts": {
        "光谷": {"district": "洪山", "aliases": ["光谷广场", "光谷步行街", "光谷天地"], "nearby": ["关山", "民族大道"]},
        "江汉路": {"district": "江岸", "aliases": ["江汉路步行街"], "nearby": ["大智路", "循礼门"]},
        "楚河汉街": {"district": "武昌", "aliases": ["汉街"], "nearby": ["中北路", "水果湖"]},
        "武广": {"district": "江汉", "aliases": ["武商广场", "武汉广场"], "nearby": ["解放大道", "中山公园"]},
        "街道口": {"district": "洪山", "aliases": [], "nearby": ["广埠屯", "珞狮路"]},
        "王家湾": {"district": "汉阳", "aliases": [], "nearby": ["龙阳大道", "墨水湖"]},
        "钟家村": {"district": "汉阳", "aliases": [], "nearby": ["汉阳大道", "归元寺"]},
        "徐东": {"district": "武昌", "aliases": ["徐东大街"], "nearby": ["销品茂", "和平大道"]},
        "中南": {"district": "武昌", "aliases": ["中南路"], "nearby": ["洪山广场", "水果湖"]},
        "永旺": {"district": "江夏", "aliases": ["江夏永旺", "永旺梦乐城"], "nearby": ["文化大道"]},
    },
    "subway_stations": {
        "广埠屯": {"district": "洪山", "line": "2号线"},
        "街道口": {"district": "洪山", "line": "2号线"},
        "光谷广场": {"district": "洪山", "line": "2号线"},
        "江汉路": {"district": "江岸", "line": "2号线/6号线"},
        "中南路": {"district": "武昌", "line": "2号线/4号线"},
        "洪山广场": {"district": "武昌", "line": "2号线/4号线"},
        "楚河汉街": {"district": "武昌", "line": "4号线"},
        "王家湾": {"district": "汉阳", "line": "3号线/4号线"},
        "钟家村": {"district": "汉阳", "line": "4号线/6号线"},
        "徐东": {"district": "武昌", "line": "5号线/8号线"},
    },
    "hospitals": {
        "协和医院": {"district": "江汉", "aliases": ["协和"], "nearby": ["解放大道", "中山公园"]},
        "同济医院": {"district": "硚口", "aliases": ["同济"], "nearby": ["解放大道", "宝丰路"]},
        "省人民医院": {"district": "武昌", "aliases": ["省医院", "人民医院"], "nearby": ["张之洞路", "首义路"]},
        "中南医院": {"district": "武昌", "aliases": [], "nearby": ["东湖路", "水果湖"]},
        "陆军总医院": {"district": "武昌", "aliases": ["广州军区总医院"], "nearby": ["武珞路"]},
    },
}

IDENTITY_PROFILES: Dict[str, Dict[str, Any]] = {
    "学生": {
        "keywords": ["学生", "大学生", "研究生", "博士生", "本科生", "新生", "毕业生"],
        "budget_hint": {"min": 500, "max": 2000, "preferred": 1200},
        "preferences": ["近地铁", "近学校", "合租友好", "性价比高"],
    },
    "上班族": {
        "keywords": ["上班族", "白领", "打工", "工作", "上班", "通勤"],
        "budget_hint": {"min": 1000, "max": 3500, "preferred": 2000},
        "preferences": ["近地铁", "交通便利", "安静", "配套齐全"],
    },
    "家庭": {
        "keywords": ["家庭", "一家三口", "一家四口", "带娃", "有孩子", "夫妻"],
        "budget_hint": {"min": 2000, "max": 5000, "preferred": 3000},
        "preferences": ["大户型", "近学校", "近医院", "小区环境好"],
    },
    "应届生": {
        "keywords": ["应届生", "刚毕业", "实习生", "校招"],
        "budget_hint": {"min": 800, "max": 2500, "preferred": 1500},
        "preferences": ["近公司", "交通便利", "性价比高", "合租友好"],
    },
}

def find_landmark(text: str) -> Optional[Dict[str, Any]]:
    """从文本中识别地标，返回匹配的地标信息"""
    text_lower = text.lower()
    
    for category, landmarks in LANDMARKS.items():
        for name, info in landmarks.items():
            if name in text:
                return {"name": name, "type": category, **info}
            for alias in info.get("aliases", []):
                if alias.lower() in text_lower:
                    return {"name": name, "type": category, **info}
    
    return None

def find_identity(text: str) -> Optional[Dict[str, Any]]:
    """从文本中识别用户身份，返回身份配置"""
    for identity, profile in IDENTITY_PROFILES.items():
        for keyword in profile["keywords"]:
            if keyword in text:
                return {"identity": identity, **profile}
    
    return None

def get_all_landmark_names() -> List[str]:
    """获取所有地标名称列表"""
    names = []
    for category, landmarks in LANDMARKS.items():
        names.extend(landmarks.keys())
        for info in landmarks.values():
            names.extend(info.get("aliases", []))
    return list(set(names))

def get_all_districts_from_landmarks() -> Dict[str, List[str]]:
    """获取每个区域对应的地标列表"""
    result: Dict[str, List[str]] = {}
    for category, landmarks in LANDMARKS.items():
        for name, info in landmarks.items():
            district = info["district"]
            if district not in result:
                result[district] = []
            result[district].append(name)
    return result
