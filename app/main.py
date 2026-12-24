from fastapi import FastAPI

app = FastAPI(
    title="QueryPilot",
    description="AI-powered natural language to SQL platform",
    version="0.1.0"
)


@app.get("/")
def root():
    return {"message": "Welcome to QueryPilot"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}