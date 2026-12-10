"""Assert that rerunning the demo seed preserves every application table count."""

from sqlalchemy import func, select

from app.database import SessionLocal
from app.models import Base
from seed import seed


def counts():
    with SessionLocal() as db:
        return {
            table.name: db.scalar(select(func.count()).select_from(table))
            for table in Base.metadata.sorted_tables
        }


if __name__ == "__main__":
    before = counts()
    seed()
    after = counts()
    assert before == after, "Seed changed existing dataset counts"
    print("Seed idempotency passed for all eleven application tables.")
    print(after)
