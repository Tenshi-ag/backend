from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.database import Base, Customer, Status
from app.seed import SAMPLES, seed


def test_seed_preserves_edits():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        assert seed(db) == len(SAMPLES)
        rows = db.scalars(select(Customer).order_by(Customer.id)).all()
        assert {row.status for row in rows} == set(Status)
        rows[0].status = Status.BLOCKED
        db.commit()
        assert seed(db) == 0
        db.commit()
        assert rows[0].status == Status.BLOCKED
        assert len(db.scalars(select(Customer)).all()) == len(SAMPLES)
