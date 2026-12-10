def main() -> None:
    """`uv run capybaraserver` 로 서버를 실행한다."""
    import uvicorn

    uvicorn.run("capybaraserver.app:app", host="127.0.0.1", port=8000, reload=True)
