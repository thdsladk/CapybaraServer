from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

# 폴더 위치: 실행 위치와 상관없이 이 파일 기준(프로젝트 루트)으로 찾는다
BASE_DIR = Path(__file__).resolve().parents[2]
IMAGE_DIR = BASE_DIR / "images"
TABLE_DIR = BASE_DIR / "tables"

# 서버 하나를 대표하는 앱 객체
app = FastAPI()


# GET / 요청에 서버 이름을 돌려준다
@app.get("/")
def root():
    return "카피바라 서버"


# GET /hello?name=몽일 요청에 이름을 넣어 인사한다
@app.get("/hello")
def hello(name: str = "카피바라"):
    return {"message": f"안녕하세요, {name}님"}


# 경로 매개변수: 경로를 변수로 받는다
# GET /image/{name} 요청에 name과 같은 이름의 그림을 돌려준다
@app.get("/image/{name}")
def image(name: str):
    """name에 따라 이미지를 제공합니다"""
    path = (IMAGE_DIR / f"{name}.png").resolve()
    # images 폴더 밖(../ 등)을 가리키거나 파일이 없으면 404
    if path.parent != IMAGE_DIR.resolve() or not path.is_file():
        raise HTTPException(status_code=404, detail="그런 이미지는 없습니다.")
    return FileResponse(path)


# GET /tables/attendance_reward 요청에 출석 보상 테이블 CSV 파일을 돌려준다
@app.get("/tables/attendance_reward")
def attendance_reward():
    # 윈도우는 .csv 를 엑셀 형식으로 인식하므로 text/csv 를 직접 지정한다
    return FileResponse(TABLE_DIR / "AttendanceRewardTable.csv", media_type="text/csv")


# GET /calculate/add?number1=1&number2=2 요청에 두 수를 더해 돌려준다
@app.get("/calculate/add")
def add(number1: int, number2: int):
    return {"result": number1 + number2}


# GET /calculate/sub?number1=5&number2=2 요청에 앞의 수에서 뒤의 수를 빼 돌려준다
@app.get("/calculate/sub")
def sub(number1: int, number2: int):
    return {"result": number1 - number2}


# GET /calculate/mul?number1=3&number2=4 요청에 두 수를 곱해 돌려준다
@app.get("/calculate/mul")
def mul(number1: int, number2: int):
    return {"result": number1 * number2}


# GET /calculate/div?number1=7&number2=2 요청에 앞의 수를 뒤의 수로 나눠 돌려준다
@app.get("/calculate/div")
def div(number1: int, number2: int):
    # 0으로는 나눌 수 없으므로 400으로 답한다
    if number2 == 0:
        raise HTTPException(status_code=400, detail="0으로 나눌 수 없습니다.")
    return {"result": number1 / number2}


# 이 파일을 직접 실행하면 Uvicorn으로 서버를 켠다
if __name__ == "__main__":
    # "파일이름:앱변수" 형식 — 이 파일 이름이 Practice.py 이므로 "Practice:app"
    uvicorn.run("Practice:app", host="0.0.0.0", port=8123, reload=True)
