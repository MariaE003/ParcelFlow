from app.core.database import engine
from sqlalchemy import text

with engine.connect() as connection:
    connection.execute(text("SELECT 1"))
    print("Database connected successfully!")
