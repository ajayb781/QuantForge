from fastapi import FastAPI
from src.api.routes import router

app = FastAPI(
    title = "QuantForge API",
    description="Event Driven Qunatative Trading Engine",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "application":"QuantForge",
        "version":"1.0.0",
        "message":"Welcome to QuantForge"
    }

@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }

@app.get("/try")
def trying():
    return{
        "blabla":"momomomo"
    }

app.include_router(router)