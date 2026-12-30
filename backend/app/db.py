from sqlalchemy import MetaData, create_engine, event
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

url = make_url(settings.database_url)
if url.drivername in ("postgres", "postgresql", "postgresql+psycopg"):
    url = url.set(drivername="postgresql+psycopg", query={**url.query, "sslmode": url.query.get("sslmode", "require")})
    engine = create_engine(url, pool_pre_ping=True, pool_size=3, max_overflow=2)
else:
    engine = create_engine(url, pool_pre_ping=True)
if engine.dialect.name == "sqlite":
    @event.listens_for(engine, "connect")
    def _foreign_keys(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    metadata = MetaData(schema="inkwell" if engine.dialect.name == "postgresql" else None)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
