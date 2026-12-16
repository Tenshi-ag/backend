import os
from typing import Annotated
from fastapi import FastAPI, Depends, Path, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from . import service
from .database import Customer, Status, session
from .schemas import Create, Change, CustomerView

app = FastAPI(
    title="Customer API",
    responses={
        422: {
            "description": "Invalid request",
            "content": {"application/json": {"example": {"detail": "Invalid request"}}},
        }
    },
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("DASHBOARD_ORIGIN", "http://localhost:5173")],
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)
Db = Annotated[Session, Depends(session)]
Id = Annotated[int, Path(gt=0, le=9007199254740991)]
missing = {404: {"description": "Customer not found"}}


@app.exception_handler(RequestValidationError)
async def invalid(request: Request, error: RequestValidationError) -> JSONResponse:
    return JSONResponse({"detail": "Invalid request"}, 422)


@app.exception_handler(service.DuplicateEmail)
async def duplicate(request: Request, error: service.DuplicateEmail) -> JSONResponse:
    return JSONResponse({"detail": "Email already exists"}, 409)


@app.exception_handler(service.MissingCustomer)
async def absent(request: Request, error: service.MissingCustomer) -> JSONResponse:
    return JSONResponse({"detail": "Customer not found"}, 404)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/customers",
    status_code=201,
    response_model=CustomerView,
    responses={409: {"description": "Email already exists"}},
)
def create_customer(data: Create, db: Db) -> Customer:
    return service.create(db, data)


@app.get("/customers", response_model=list[CustomerView])
def list_customers(db: Db, status: Status | None = None) -> list[Customer]:
    return service.customers(db, status)


@app.get("/customers/{customer_id}", response_model=CustomerView, responses=missing)
def get_customer(customer_id: Id, db: Db) -> Customer:
    return service.get(db, customer_id)


@app.patch(
    "/customers/{customer_id}/status", response_model=CustomerView, responses=missing
)
def change_status(customer_id: Id, data: Change, db: Db) -> Customer:
    return service.update(db, customer_id, data.status)


@app.delete("/customers/{customer_id}", status_code=204, responses=missing)
def delete_customer(customer_id: Id, db: Db) -> None:
    service.delete(db, customer_id)
