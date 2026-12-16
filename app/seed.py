"""Load optional demo customers into the configured SQLite database."""

from datetime import UTC, datetime, timedelta

from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import Session

from .database import Customer, Status, engine
from .schemas import Create

SAMPLES = [
    ("Lucía Vega", "lucia.vega", Status.ACTIVE),
    ("Martín Solís", "martin.solis", Status.PENDING),
    ("Elena Ruiz", "elena.ruiz", Status.BLOCKED),
    ("Andrés Soto", "andres.soto", Status.ACTIVE),
    ("Julia Lara", "julia.lara", Status.PENDING),
    ("Pablo Gil", "pablo.gil", Status.ACTIVE),
    ("Mariana Flores", "mariana.flores", Status.ACTIVE),
    ("Diego Reyes", "diego.reyes", Status.BLOCKED),
    ("Sofía Torres", "sofia.torres", Status.PENDING),
    ("Emilio Díaz", "emilio.diaz", Status.ACTIVE),
    ("Renata Cruz", "renata.cruz", Status.ACTIVE),
    ("Mateo Silva", "mateo.silva", Status.ACTIVE),
]


def seed(db: Session) -> int:
    now = datetime.now(UTC)
    records = []
    for index, (name, alias, status) in enumerate(SAMPLES):
        data = Create(name=name, email=f"{alias}@example.com")
        registered = now - timedelta(days=index * 3)
        records.append(
            {
                **data.model_dump(),
                "status": status,
                "created_at": registered.isoformat(timespec="milliseconds").replace(
                    "+00:00", "Z"
                ),
            }
        )

    statement = (
        insert(Customer)
        .values(records)
        .on_conflict_do_nothing(index_elements=[Customer.email])
    )
    return len(db.scalars(statement.returning(Customer.id)).all())


if __name__ == "__main__":
    with Session(engine) as session, session.begin():
        added = seed(session)
    print(f"Clientes agregados: {added}. Existentes: {len(SAMPLES) - added}.")
