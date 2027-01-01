from fastapi import FastAPI

from app.company.route import router as company_router
from app.company.route import samples_router
from app.interview_round import model as interview_round_model  # noqa: F401  (registers the table)

app = FastAPI(title="Interview Tracker")
app.include_router(company_router)
app.include_router(samples_router)
