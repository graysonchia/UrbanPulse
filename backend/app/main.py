from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import alerts, analytics, auth, readings, sensors, ws

app = FastAPI(
    title="UrbanPulse API",
    description="Real-time urban sensor monitoring for Greater Kuala Lumpur.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in (auth.router, sensors.router, readings.router, alerts.router, analytics.router):
    app.include_router(router, prefix="/api")

app.include_router(ws.router)


@app.get("/")
async def root() -> dict[str, str]:
    return {"name": "UrbanPulse API", "docs": "/docs", "health": "/health"}


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8005, reload=True)
