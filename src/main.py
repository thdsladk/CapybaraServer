# 주석
"""
AI 시대의 파이썬은 국민 교양 언어
- 특징으로는 간결하다.
- 키워드가 35개 밖에 안된다.
AI/웹/앱 서비스를 빠르게 개발할 수 있다.
특히 AI 모델 90%는 파이썬 환경에서 학습하였다. ->AI 라이브러리가 많다.

"""
import csv
import secrets
from pathlib import Path

import supabase
import uvicorn
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic_settings import BaseSettings, SettingsConfigDict
from starlette.responses import FileResponse
from pydantic import BaseModel
from supabase_auth.errors import AuthApiError

# 폴더 위치: 실행 위치와 상관없이 이 파일 기준(프로젝트 루트)으로 찾는다
BASE_DIR = Path(__file__).resolve().parents[1]
TABLE_DIR = BASE_DIR / "tables"


# 데이터들
players = {}


# HTTP(S) Request에서 헤더에 있는 "Bearer"를 의미
bearer_scheme = HTTPBearer()



# .env 파일 읽어오기
class Settings(BaseSettings):
    # 실행 위치와 상관없이 프로젝트 루트의 .env를 읽는다 (utf-8-sig: 윈도우 메모장이 붙이는 BOM 제거)
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", env_file_encoding="utf-8-sig")
    supabase_url: str
    supabase_publishable_key: str

settings = Settings()
print(settings.supabase_url)
print(settings.supabase_publishable_key)


from supabase import create_client

# 수파베이스 연결
def make_supabase_client():
    return supabase.create_client(
        settings.supabase_url,
        settings.supabase_publishable_key
    )



tokens = {}

# Bearer 토큰을 검사해서 누구 이메일인지 알아내는 함수
def get_current_user(credentials =Depends(bearer_scheme)):
    # 요청 헤더에 토큰이 없거나.. 우리가 준 토큰이 아니라면 401 에러
    if credentials is None or credentials.credentials not in tokens:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")

    # 있다면? 누구 이메일인지 반환
    return {"email": tokens[credentials.credentials]}



# 서버 하나를 대표하는 앱 객체
app = FastAPI()


# 회원 가입 또는 로그인 요청 POST 데이터
class AccountRequest(BaseModel):
    email : str
    password: str


@app.get("/player")
def get_player(user=Depends(get_current_user)):
    return players.get(user["email"],{})


@app.post("/player")
def save_player(player_data : dict,user=Depends(get_current_user)):
    players[user["email"]] = player_data
    return player_data


@app.post("/auth/register")
def register(body:AccountRequest):
    # 수파베이스 연결
    client = make_supabase_client()

    try:
        result = client.auth.signup({
            "email": body.email,
            "password": body.password,
        })
    except AuthApiError as error:
        # 중복된 계정이면 에러코드 400과 이유를 반환.
        if error.code == "user_already_exists":
            raise HTTPException(status_code = 400, detail = "이미 가입한 이메일입니다.")
        raise

    return {"email":body.email,"access_token":result.session.access_token}

@app.post("/auth/login")
def login(body:AccountRequest):
    # 수파베이스 연결
    client = make_supabase_client()

    try:
        result = client.auth.sign_in_with_password({
            "email": body.email,
            "password": body.password,
        })
    except AuthApiError as error:
        # 중복된 계정이면 에러코드 401과 이유를 반환.
            raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")

    return {"email":body.email,"access_token":result.session.access_token}


# GET /tables/attendance_reward 요청에 출석 보상 테이블 CSV를 읽어 JSON으로 돌려준다
@app.get("/tables/attendance_reward")
def attendance_reward():
    rewards = []
    # 첫 줄(day,type,amount)을 칸 이름으로 쓰고 한 줄씩 딕셔너리로 읽는다
    with open(TABLE_DIR / "AttendanceRewardTable.csv", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            # CSV의 칸은 모두 글자라서 숫자는 int로 바꾼다
            rewards.append({
                "day": int(row["day"]),
                "type": row["type"],
                "amount": int(row["amount"]),
            })
    # JsonUtility는 맨 바깥이 { }인 JSON만 읽으므로 목록에 rewards라는 이름을 붙인다
    return {"rewards": rewards}


# 이 파일을 직접 실행하면 Uvicorn으로 서버를 켠다
if __name__ == "__main__":
    # "파일이름:앱변수" 형식 — 이 파일 이름이 main.py 이므로 "main:app"
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
