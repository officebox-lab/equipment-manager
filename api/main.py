from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routers import items, loans
from models.database import init_db

app = FastAPI(
    title="Equipment Manager",
    description="Office Equipment Loan Management API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    init_db()

app.include_router(items.router, prefix="/items", tags=["items"])
app.include_router(loans.router, prefix="/loans", tags=["loans"])

@app.get("/")
def root():
    return {"message": "Equipment Manager API is running"}
