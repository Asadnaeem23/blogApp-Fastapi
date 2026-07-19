import asyncio

from sqlalchemy import text

from database import engine


async def main():
    async with engine.begin() as conn:
        await conn.execute(
            text("CREATE TABLE IF NOT EXISTS __write_probe (id INTEGER PRIMARY KEY)"),
        )
        await conn.execute(text("INSERT INTO __write_probe DEFAULT VALUES"))
        await conn.execute(text("DELETE FROM __write_probe"))
    print("async sqlalchemy write probe ok")


asyncio.run(main())
