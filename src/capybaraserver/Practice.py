import uvicorn
from fastapi import FastAPI

# 서버 하나를 대표하는 앱 객체
app = FastAPI()

# 서버 하나를 대표하는 앱 객체


@app.get("/")
def root():
    return ("이것은 카피바라 서버입니다.")
@app.get("/hello")
def hello():
    return {'message':'안녕하세요'}

# 이 파일을 직접 실행하면 Uvicorn으로 서버를 켠다
if __name__ == "__main__":
    # "파일이름:앱변수" 형식 — 이 파일 이름이 Practice.py 이므로 "Practice:app"
    uvicorn.run("Practice:app", host="0.0.0.0", port=8000, reload=True)

