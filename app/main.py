from fastapi import FastAPI

from app.company.route import router as company_router
from app.interview_round.route import company_rounds_router
from app.interview_round.route import router as round_router
from app.user.route import router as user_router

app = FastAPI(title="Interview Tracker")
app.include_router(user_router)
app.include_router(company_router)
app.include_router(round_router)
app.include_router(company_rounds_router)
