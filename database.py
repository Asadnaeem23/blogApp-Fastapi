
from collections.abc import AsyncGenerator
import asyncio

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from config import settings

db_url = settings.database_url
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql+asyncpg://", 1)
elif db_url.startswith("postgresql://"):
    db_url = db_url.replace("postgresql://", "postgresql+asyncpg://", 1)

SQLALCHEMY_DATABASE_URL = db_url

# For sqlite we need check_same_thread=False, for postgres we don't
connect_args = {}
if SQLALCHEMY_DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args=connect_args,
)

SessionLocal = async_sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


_schema_initialized = False
_schema_init_lock: asyncio.Lock | None = None


async def ensure_schema_initialized() -> None:
    global _schema_initialized, _schema_init_lock

    if _schema_initialized:
        return

    if _schema_init_lock is None:
        _schema_init_lock = asyncio.Lock()

    async with _schema_init_lock:
        if _schema_initialized:
            return

        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        _schema_initialized = True


async def get_db() -> AsyncGenerator[AsyncSession]:
    await ensure_schema_initialized()

    async with SessionLocal() as db:
        yield db
