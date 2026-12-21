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


import eq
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


# HTTP(S) Request에서 헤더에 있는 "Bearer"를 의미
bearer_scheme = HTTPBearer()



# .env 파일 읽어오기
class Settings(BaseSettings):
    # 실행 위치와 상관없이 프로젝트 루트의 .env를 읽는다 (utf-8-sig: 윈도우 메모장이 붙이는 BOM 제거)
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", env_file_encoding="utf-8-sig")
    supabase_url: str
    supabase_publishable_key: str

settings = Settings()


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
    if credentials is None :
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")

    # 수파베이스 연결
    client = make_supabase_client()

    # 클라이언트가 넘겨준 Bearer 토큰을 통해 수파베이스에게 누구인지 물어본다.
    try:
        result = client.auth.get_user(credentials.credentials)
    except AuthApiError as error:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")

    # 있다면? 누구인지와, DB에 그 사람으로 요청할 때 쓸 토큰을 함께 반환
    return {"user_id" : result.user.id, "token": credentials.credentials}


# 로그인한 사용자의 토큰을 실은 수파베이스 연결. DB가 이 요청을 그 사용자(authenticated)로 보고 RLS 정책을 적용한다.
def make_user_supabase_client(token: str):
    client = make_supabase_client()
    client.postgrest.auth(token)
    return client



# 서버 하나를 대표하는 앱 객체
app = FastAPI()


# 회원 가입 또는 로그인 요청 POST 데이터
class AccountRequest(BaseModel):
    email : str
    password: str

@app.get("/")
def root():
    return "카피바라 서버 준비 완료!"


@app.get("/player")
def get_player(user=Depends(get_current_user)):
    # 로그인한 사용자로 수파베이스 연결
    client = make_user_supabase_client(user["token"])

    result = (client.table("player_data")               # 해당 테이블에서
    .select("data")                                     # 해당 컬럼의 데이터를 선택
    .eq("user_id",user["user_id"])              # UserId가 같은 것들만
    .execute())

    if not result.data:
        return {}

    return result.data[0]["data"]


@app.post("/player")
def save_player(player_data : dict,user=Depends(get_current_user)):
    # 로그인한 사용자로 수파베이스 연결
    client = make_user_supabase_client(user["token"])

    # upsert vs update와의 차이점은 : 넘겨주지 않은 데이터는 null이 아니라 기존것을 쓴다.
    client.table("player_data").upsert({
        "user_id": user["user_id"],
        "data": player_data,
    },
        on_conflict="user_id"
    ).execute()

    return player_data


@app.post("/auth/register")
def register(body:AccountRequest):
    # 수파베이스 연결
    client = make_supabase_client()

    try:
        result = client.auth.sign_up({
            "email": body.email,
            "password": body.password,
        })
    except AuthApiError as error:
        # 중복된 계정이면 에러코드 400과 이유를 반환.
        if error.code == "user_already_exists":
            raise HTTPException(status_code = 400, detail = "이미 가입한 이메일입니다.")
        # 그 외 수파베이스 오류(비밀번호 규칙 위반 등)는 이유를 그대로 400으로 알려 준다
        raise HTTPException(status_code=400, detail=error.message)

    # 수파베이스에서 이메일 인증이 켜져 있으면 가입해도 세션(토큰)이 오지 않는다
    if result.session is None:
        raise HTTPException(status_code=400, detail="가입되었습니다. 이메일 인증 후 로그인해 주세요.")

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


# GET /tables/attendance_reward 요청에 수파베이스 attendance_rewards 테이블을 읽어 JSON으로 돌려준다
# 테이블은 로그인한 사용자(authenticated)만 읽을 수 있으므로 그 사용자의 토큰으로 읽는다
@app.get("/tables/attendance_reward")
def attendance_reward(user=Depends(get_current_user)):
    client = make_user_supabase_client(user["token"])

    result = (
        # nosql , linq 문법
        client.table("attendance_rewards")
        .select("day,type,amount")
        .order('day')
        .execute()
    )

    return {"rewards":result.data}


# GET /tables/upgrade_specs 요청에 수파베이스 upgrade_specs 테이블의 모든 행을 JSON으로 돌려준다
# 테이블은 로그인한 사용자(authenticated)만 읽을 수 있으므로 그 사용자의 토큰으로 읽는다
@app.get("/tables/upgrade_specs")
def upgrade_specs(user=Depends(get_current_user)):
    client = make_user_supabase_client(user["token"])

    result = (
        client.table("upgrade_specs")
        .select("*")            # 모든 컬럼
        .execute()
    )
    # JsonUtility는 맨 바깥이 { }인 JSON만 읽으므로 목록에 이름을 붙인다
    return {"upgrade_specs": result.data}


from datetime import datetime,timezone,timedelta

# 세계 표준 시로부터 시차 9시간 적용
KST = timezone(timedelta(hours = 9))

@app.get("/time")
def server_time():
    now = datetime.now(KST)
    return {"now" : now}



# 이 파일을 직접 실행하면 Uvicorn으로 서버를 켠다
if __name__ == "__main__":
    # "파일이름:앱변수" 형식 — 이 파일 이름이 main.py 이므로 "main:app"
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
