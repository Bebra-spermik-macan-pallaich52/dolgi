import uvicorn

from app.main import main_app


if __name__ == "__main__":
    uvicorn.run(main_app, host="127.0.0.1", port=8000, proxy_headers=False)
