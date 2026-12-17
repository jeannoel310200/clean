from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.register.model import Register

class RegisterRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_email(self, email: str) -> Register | None:
        result = await self.db.execute(
            select(Register).where(Register.register_email == email)
        )
        return result.scalar_one_or_none()

    async def get_by_code(self, code: str) -> Register | None:
        result = await self.db.execute(
            select(Register).where(Register.code_verification == code)
        )
        return result.scalar_one_or_none()


    