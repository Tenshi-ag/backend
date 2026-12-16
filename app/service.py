from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .database import Customer, Status
from .schemas import Create


class DuplicateEmail(Exception):
    pass


class MissingCustomer(Exception):
    pass


def create(db: Session, data: Create) -> Customer:
    customer = Customer(**data.model_dump())
    db.add(customer)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        if db.scalar(select(Customer.id).where(Customer.email == data.email)):
            raise DuplicateEmail from error
        raise
    return customer


def customers(db: Session, status: Status | None) -> list[Customer]:
    query = select(Customer).order_by(Customer.id)
    if status:
        query = query.where(Customer.status == status)
    return list(db.scalars(query))


def get(db: Session, customer_id: int) -> Customer:
    customer = db.get(Customer, customer_id)
    if customer is None:
        raise MissingCustomer
    return customer


def update(db: Session, customer_id: int, status: Status) -> Customer:
    customer = get(db, customer_id)
    customer.status = status
    db.commit()
    return customer


def delete(db: Session, customer_id: int) -> None:
    db.delete(get(db, customer_id))
    db.commit()
