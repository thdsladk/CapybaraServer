from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from starlette.responses import FileResponse

# 폴더 위치: 실행 위치와 상관없이 이 파일 기준(프로젝트 루트)으로 찾는다
BASE_DIR = Path(__file__).resolve().parents[2]
IMAGE_DIR = BASE_DIR / "images"
TABLE_DIR = BASE_DIR / "tables"

# 서버 하나를 대표하는 앱 객체
app = FastAPI()

# 서버 하나를 대표하는 앱 객체


@app.get("/")
def root():
    return ("이것은 카피바라 서버입니다.")
@app.get("/hello")
def hello():
    return {'message':'안녕하세요'}

@app.get("/image/{name}")
def image(name :str):
    path = (IMAGE_DIR / f"{name}.png").resolve()
    # images 폴더 밖(../ 등)을 가리키거나 파일이 없으면 404
    if path.parent != IMAGE_DIR.resolve() or not path.is_file():
        raise HTTPException(status_code=404, detail="그런 이미지 엄서용")
    return FileResponse(path)


@app.get("/tables/AttendanceRewardTable")
def attendance_reward_table():
    return FileResponse(TABLE_DIR / 'AttendanceRewardTable.csv', media_type='text/csv')



# 이 파일을 직접 실행하면 Uvicorn으로 서버를 켠다
if __name__ == "__main__":
    # "파일이름:앱변수" 형식 — 이 파일 이름이 Practice.py 이므로 "Practice:app"
    uvicorn.run("Practice:app", host="0.0.0.0", port=8123, reload=True)

