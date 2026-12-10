from fastapi import FastAPI

app = FastAPI(title="CapybaraServer", version="0.1.0")


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Hello from capybaraserver!"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/add")
def add(num1: int, num2: int) -> dict[str, int]:
    """쿼리 파라미터 예시: /add?num1=3&num2=2"""
    return {"result": num1 + num2}
