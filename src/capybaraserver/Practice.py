import csv
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

# 폴더 위치: 실행 위치와 상관없이 이 파일 기준(프로젝트 루트)으로 찾는다
BASE_DIR = Path(__file__).resolve().parents[2]
IMAGE_DIR = BASE_DIR / "images"
TABLE_DIR = BASE_DIR / "tables"

# 계정들 : {이메일 : 비밀번호 }
accounts = {"a@a.com" :"a12341234"}


# 서버 하나를 대표하는 앱 객체
app = FastAPI()

# 회원 강비 또는 로그인 요청 POST 데이터
class AccountRequest(BaseModel):
    email : str
    password: str


# GET /auth/register?email=capy@dev.com&password=1234qwer!

@app.post("/auth/register")
def register(body:AccountRequest):
    # 중복된 계정이면 에러코드 400과 이유를 반환.
    if body.email in accounts:
        raise HTTPException(status_code = 400, detail = "이미 가입한 이메일입니다.")

    accounts[body.email] = body.password
    return {"result":True}

@app.post("/auth/login")
def login(body:AccountRequest):
    # 없거나 틀린 계정은 401로 반환한다.
    if accounts.get(body.email) != body.password :
        raise HTTPException(status_code=401,detail="이메일 또는 비밀번호가 올바르지 않습니다.")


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
    # "파일이름:앱변수" 형식 — 이 파일 이름이 Practice.py 이므로 "Practice:app"
    uvicorn.run("Practice:app", host="0.0.0.0", port=8000, reload=True)
