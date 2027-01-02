from fastapi import FastAPI

from app.companies.route import router as companies_router
from app.interview_rounds.route import company_rounds_router
from app.interview_rounds.route import router as rounds_router
from app.users.route import router as users_router

app = FastAPI(title="Interview Tracker")
app.include_router(users_router)
app.include_router(companies_router)
app.include_router(rounds_router)
app.include_router(company_rounds_router)
