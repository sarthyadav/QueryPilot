from fastapi import FastAPI
from app.api.query_routes import router
from app.core.api_errors import register_exception_handlers

app = FastAPI(
    title="QueryPilot",
    description="AI-powered natural language to SQL platform",
    version="0.1.0"
)
app.include_router(router)

register_exception_handlers(app)

@app.get("/")
def root():
    return {"message": "Welcome to QueryPilot"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}