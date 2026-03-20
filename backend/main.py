# -*- coding: utf-8 -*-
import os
import json
import re
from typing import Optional, List
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Depends, status, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm, HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field, EmailStr
from sqlalchemy.orm import Session
from datetime import timedelta

# 导入自定义鉴权/数据库模块
import models
import database
import auth

from landmarks import find_landmark, find_identity, get_all_landmark_names

env_file = Path(__file__).parent / ".env"
if env_file.exists():
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value

# ---------------------- 初始化数据库 ----------------------
models.Base.metadata.create_all(bind=database.engine)

# ---------------------- 新增：BearerAuth 安全配置 ----------------------
bearer_scheme = HTTPBearer()  # 定义Bearer Token方案

# ---------------------- 创建FastAPI实例 ----------------------
app = FastAPI(
    title="zufang-analysis backend",
    # 声明安全方案，让文档显示BearerAuth选项
    swagger_ui_init_oauth={
        "clientId": "zufang-analysis-client",
        "appName": "租房分析系统",
    }
)

# ---------------------- 跨域配置 ----------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # 前端地址
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------- 原有业务模型 ----------------------
class ParseRequest(BaseModel):
    text: str = Field(..., min_length=1)
    min_price: int = Field(..., ge=0)
    max_price: int = Field(..., ge=0)
    districts: List[str] = Field(default_factory=list)


class ParseResponse(BaseModel):
    priceMin: int
    priceMax: int
    areaMin: int
    district: str
    districts: List[str] = Field(default_factory=list)
    identity: Optional[str] = None
    landmark: Optional[str] = None
    landmarkDistrict: Optional[str] = None
    preferValue: bool = False
    raw: Optional[str] = None

# ---------------------- 原有业务逻辑 ----------------------
SYSTEM_PROMPT = """你是一个智能租房助手。请从用户的找房需求中抽取结构化信息，并严格输出 JSON。

字段说明：
- priceMin, priceMax: 月租预算区间（整数，单位：元/月）。如果用户给的是一个值（如"1800左右"），默认区间为 ±20%。如果用户没提到预算，返回 0。
- areaMin: 面积下限（整数，单位：㎡）。如果用户没提到则为 0。
- districts: 区域数组。根据用户提到的地标或区域，映射到对应的行政区域。如果用户没明确区域，返回 ["全部"]。
- identity: 用户身份识别。可选值："学生"、"上班族"、"家庭"、"应届生"。根据用户描述推断。
- landmark: 用户提到的地标名称（如"武汉大学"、"光谷"）。如果没有则返回 null。
- preferValue: 布尔值。如果用户提到"划算"、"性价比"、"便宜"、"实惠"等词，返回 true。

身份推断规则：
- 提到"学生"、"大学生"、"学校"相关 → identity="学生"，预算默认 800-2000
- 提到"上班"、"工作"、"通勤" → identity="上班族"，预算默认 1000-3500
- 提到"家庭"、"孩子"、"一家" → identity="家庭"，预算默认 2000-5000
- 提到"刚毕业"、"应届" → identity="应届生"，预算默认 800-2500

地标映射规则（重要）：
- "武汉大学"、"武大" → 映射到 "武昌" 区
- "华中科技大学"、"华科" → 映射到 "洪山" 区
- "光谷" → 映射到 "洪山" 区
- "江汉路" → 映射到 "江岸" 区
- "汉街"、"楚河汉街" → 映射到 "武昌" 区
- 其他高校、商圈、地铁站根据地理位置映射到对应区域

限制：
- districts 中的每个区域必须是候选列表中的一个，或 "全部"。
- 输出必须是单个 JSON 对象，不能包含多余文本，不要用markdown代码块包裹。

示例：
用户说"我是武汉大学的学生，想在学校附近租房" -> {"priceMin":800, "priceMax":2000, "areaMin":0, "districts":["武昌"], "identity":"学生", "landmark":"武汉大学", "preferValue":false}
用户说"光谷附近1500左右的房子，要性价比高的" -> {"priceMin":1200, "priceMax":1800, "areaMin":0, "districts":["洪山"], "identity":null, "landmark":"光谷", "preferValue":true}
用户说"洪山或武昌的房子" -> {"priceMin":0, "priceMax":0, "areaMin":0, "districts":["洪山","武昌"], "identity":null, "landmark":null, "preferValue":false}
"""


def _clamp(v: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, v))


def _extract_json(text: str) -> dict:
    """从文本中提取JSON对象"""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    
    match = re.search(r"\{[^{}]*\}", text, re.DOTALL)
    if match:
        return json.loads(match.group())
    return json.loads(text)

# ---------------------- 原有接口 ----------------------
@app.get("/health")
def health():
    return {"ok": True}


@app.post("/api/parse", response_model=ParseResponse)
async def parse(
    req: ParseRequest,
    # 修改：改用Security接收Bearer Token
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db)
):
    try:
        base_url = os.getenv("LLM_BASE_URL", "https://open.bigmodel.cn/api/paas/v4").rstrip("/")
        api_key = os.getenv("LLM_API_KEY", "").strip()
        model = os.getenv("LLM_MODEL", "glm-4-flash").strip()

        print(f"[DEBUG] base_url={base_url}")
        print(f"[DEBUG] model={model}")
        print(f"[DEBUG] api_key前5位={api_key[:5] if api_key else 'None'}")

        lo = min(req.min_price, req.max_price)
        hi = max(req.min_price, req.max_price)

        valid_districts = req.districts or []
        district_hint = json.dumps(valid_districts, ensure_ascii=False)
        landmark_names = get_all_landmark_names()[:50]
        landmark_hint = "、".join(landmark_names)

        user_prompt = f"""用户需求：{req.text}

候选区域列表（districts 只能从这里选，或返回["全部"]）：{district_hint}

常见地标（landmark 字段可从中选择）：{landmark_hint}

请直接输出JSON：{{"priceMin":..., "priceMax":..., "areaMin":..., "districts":[...], "identity":..., "landmark":..., "preferValue":...}}"""

        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.1,
        }

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

        url = f"{base_url}/chat/completions"
        print(f"[INFO] 调用 LLM API: {url}, model={model}")
        
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(url, headers=headers, json=payload)
            if r.status_code >= 400:
                print(f"[ERROR] LLM API 调用失败: status={r.status_code}, body={r.text}")
                raise HTTPException(status_code=502, detail=f"LLM error {r.status_code}: {r.text}")

            data = r.json()
            content = data["choices"][0]["message"]["content"]
            print(f"[INFO] LLM 响应: {content}")

        try:
            obj = _extract_json(content)
        except Exception as e:
            print(f"[ERROR] JSON解析失败: {e}, content={content}")
            raise HTTPException(status_code=502, detail=f"Invalid JSON from LLM: {content}")

        price_min = int(obj.get("priceMin", 0))
        price_max = int(obj.get("priceMax", 0))
        area_min = int(obj.get("areaMin", 0))
        identity = obj.get("identity")
        landmark = obj.get("landmark")
        prefer_value = bool(obj.get("preferValue", False))
        
        if identity and identity not in ["学生", "上班族", "家庭", "应届生"]:
            identity = None
        
        landmark_district = None
        if landmark:
            landmark_info = find_landmark(landmark)
            if landmark_info:
                landmark_district = landmark_info.get("district")
                print(f"[INFO] 地标 '{landmark}' 映射到区域: {landmark_district}")
        
        raw_districts = obj.get("districts", [])
        if isinstance(raw_districts, str):
            raw_districts = [raw_districts]
        
        result_districts = []
        for d in raw_districts:
            d = str(d).strip()
            if d == "全部" or d in valid_districts:
                result_districts.append(d)
        
        if landmark_district and landmark_district in valid_districts:
            if landmark_district not in result_districts:
                result_districts = [landmark_district]
                print(f"[INFO] 使用地标对应区域 '{landmark_district}' 覆盖LLM推断的区域")
        
        if not result_districts:
            result_districts = ["全部"]
        
        result_districts = list(dict.fromkeys(result_districts))
        
        print(f"[INFO] 解析结果: 价格{price_min}-{price_max}, 面积>={area_min}, 区域={result_districts}, 身份={identity}, 地标={landmark}, 性价比={prefer_value}")

        if price_min == 0 and price_max == 0:
            if identity == "学生":
                price_min, price_max = 800, 2000
            elif identity == "上班族":
                price_min, price_max = 1000, 3500
            elif identity == "家庭":
                price_min, price_max = 2000, 5000
            elif identity == "应届生":
                price_min, price_max = 800, 2500
            else:
                price_min = lo
                price_max = hi
            print(f"[INFO] 用户未指定预算，根据身份/默认设置范围: {price_min}-{price_max}")
        
        price_min = _clamp(price_min, lo, hi)
        price_max = _clamp(price_max, lo, hi)
        if price_min > price_max:
            price_min, price_max = price_max, price_min
        if area_min < 0:
            area_min = 0

        district = result_districts[0] if len(result_districts) == 1 else "全部"

        return ParseResponse(
            priceMin=price_min, 
            priceMax=price_max, 
            areaMin=area_min, 
            district=district,
            districts=result_districts,
            identity=identity,
            landmark=landmark,
            landmarkDistrict=landmark_district,
            preferValue=prefer_value,
            raw=content
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] 未预期的错误: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

# ---------------------- 新增：用户登录/注册接口 ----------------------
# 注册请求模型
class UserCreate(BaseModel):
    username: str          # 用户名（3-16位）
    password: str          # 密码（6位以上）
    email: Optional[EmailStr] = None  # 邮箱（可选）

# 注册响应模型
class UserResponse(BaseModel):
    id: int
    username: str
    email: Optional[EmailStr] = None
    class Config:
        orm_mode = True  # 支持ORM模型转JSON

# 登录响应模型
class TokenResponse(BaseModel):
    token: str           # JWT Token
    token_type: str = "bearer"  # Token类型
    user: UserResponse   # 用户信息

# 注册接口
@app.post("/api/user/register", response_model=UserResponse)
def register(
    user: UserCreate,
    db: Session = Depends(database.get_db)
):
    try:
        # 验证用户名和密码长度
        if len(user.username) < 3 or len(user.username) > 16:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名长度必须在3-16位之间"
            )
        if len(user.password) < 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="密码长度必须至少6位"
            )
        
        # 检查用户名是否已存在
        db_user = auth.get_user(db, username=user.username)
        if db_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已存在，请更换用户名"
            )
        
        # 加密密码并创建用户
        hashed_password = auth.get_password_hash(user.password)
        db_user = models.User(
            username=user.username,
            password=hashed_password,
            email=user.email
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        return db_user
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"[ERROR] 注册失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"注册失败: {str(e)}"
        )

# 登录接口
@app.post("/api/user/login", response_model=TokenResponse)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),  # 接收用户名密码
    db: Session = Depends(database.get_db)
):
    # 验证用户是否存在
    user = auth.get_user(db, username=form_data.username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名不存在",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # 验证密码是否正确
    if not auth.verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # 生成Token
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.username},  # sub存储用户名
        expires_delta=access_token_expires
    )
    # 返回Token和用户信息
    return {
        "token": access_token,
        "user": user
    }