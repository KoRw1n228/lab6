from fastapi import FastAPI
from app.routes import router

app = FastAPI(title="Library API with JWT Authentication")

app.include_router(router)

@app.get("/")
def read_root():
    return {"message": "Auth API is running"}