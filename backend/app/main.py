from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.products import router as products_router
from app.api.customers import router as customers_router
from app.api.dashboard import router as dashboard_router
from app.api.agent import router as agent_router
from app.api.auth import router as auth_router
from app.api.users import router as users_router

app = FastAPI(title="Shares Admin API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(users_router, prefix="/api/users", tags=["users"])
app.include_router(products_router, prefix="/api/products", tags=["products"])
app.include_router(customers_router, prefix="/api/customers", tags=["customers"])
app.include_router(dashboard_router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(agent_router, prefix="/api/agent", tags=["agent"])


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}
