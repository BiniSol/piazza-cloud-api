
from fastapi import FastAPI

app = FastAPI(
    title="Piazza API",
    description="Discussion platform backend",
    version="0.1.0"
)

@app.get("/hello")
def hello():
    return {"message": "Hello world!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
