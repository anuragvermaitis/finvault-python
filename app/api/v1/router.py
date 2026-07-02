from fastapi import APIRouter

from app.modules.accounts.router import router as accounts_router
from app.modules.analytics.router import router as analytics_router
from app.modules.auth.router import router as auth_router
from app.modules.budgets.router import router as budgets_router
from app.modules.investments.router import router as investments_router
from app.modules.notifications.router import router as notifications_router
from app.modules.transactions.router import router as transactions_router
from app.modules.users.router import router as users_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(accounts_router)
api_router.include_router(transactions_router)
api_router.include_router(budgets_router)
api_router.include_router(investments_router)
api_router.include_router(analytics_router)
api_router.include_router(notifications_router)
