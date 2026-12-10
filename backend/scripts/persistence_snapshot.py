"""Print counts and hashes only, to compare database state across restarts."""

import hashlib
import json

from sqlalchemy import select

from app.database import engine
from app.models import Base


def snapshot():
    result = {}
    with engine.connect() as connection:
        for table in Base.metadata.sorted_tables:
            rows = [dict(row) for row in connection.execute(select(table).order_by(table.c.id)).mappings()]
            digest = hashlib.sha256(json.dumps(rows, default=str, sort_keys=True).encode()).hexdigest()
            result[table.name] = {"count": len(rows), "sha256": digest}
    return result


if __name__ == "__main__":
    print(json.dumps(snapshot(), sort_keys=True))
