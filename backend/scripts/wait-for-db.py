import time

from sqlalchemy import text

from app.database import engine

for attempt in range(30):
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        break
    except Exception:
        if attempt == 29:
            raise
        time.sleep(1)
