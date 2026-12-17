from fastapi import HTTPException,status

import secrets

from app.modules.register.schema import RegisterCreate,RegisterRead
from app.modules.register.repository import RegisterRepository
from app.modules.users.repository import UserRepository

_CODE_ATTEMPTS = 5

class CodeGenerate:

    def __init__(self,code_repo:RegisterRepository):
        self.code_repo = code_repo

    @staticmethod
    def _generate_code_verify() -> str:
        return f"{secrets.randbelow(1_000_000):06d}"

    async def generate_code_user(self):
        code_user: str | None = None
        for _ in range(_CODE_ATTEMPTS):
            candidate = self._generate_code_verify()
            if not await self.code_repo.get_by_code(candidate):
                code_user = candidate
                break

        if code_user is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Code generation failed",
            )
        return code_user


class RegisterService:
    def __init__(
        self,
        code:CodeGenerate,
        repo:RegisterRepository,
        user_repo:UserRepository
    ):
        self.code = code
        self.repo = repo
        self.user_repo = user_repo

    @staticmethod
    def _normalize_email(email: str) -> str:
        return str(email).strip().lower()


    async def _ensure_email_available(self, email: str) -> None:
        if await self.user_repo.get_by_email(email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Email already registered"
            )

    async def _remove_existing_pending_registration(self, email: str) -> None:
        existing_pending = await self.repo.get_by_email(email)
        if existing_pending:
            await self.repo.delete(existing_pending)
        return
            

    async def _send_verification_email(self, email: str, code: str) -> None:
        try:
            sent = await self.send_an_email(email, code)
        except Exception as exc:
            logger.exception("Échec d'envoi de l'email de vérification")
            raise VerificationEmailFailed() from exc
        if not sent:
            raise VerificationEmailFailed()

    async def _save_pending_registration(
        self, email: str, data: UserCreate, code: str
    ) -> PendingRegistration:
        # Une tentative précédente jamais confirmée est remplacée, pas accumulée.
        await self.pending_repo.delete_by_email(email)
        return await self.pending_repo.create(
            PendingRegistrationCreate(
                email=email,
                hashed_password=hash_password(data.password),
                first_name=data.first_name,
                last_name=data.last_name,
                phone=data.phone,
                gender=data.gender,
                code_verification=code,
            )
        )

    async def register(self, data: RegisterCreate) -> RegisterRead:
        email = self._normalize_email(data.email)
        await self._ensure_email_available(email)
    
        await self._remove_existing_pending_registration(email)
    
        code = await self.code.generate_code_verification()
        await self._send_verification_email(email, code)
    
        pending = await self._save_pending_registration(email, data, code)
        return RegisterRead.from_pending(pending)