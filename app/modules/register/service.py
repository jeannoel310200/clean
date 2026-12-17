

from app.modules.register.schema import Register

class RegisterService:

    def __init__(self):
        pass

    @staticmethod
    def _normalize_email(email: str) -> str:
        return str(email).strip().lower()

    async def register(self, data: Register) -> PendingRegistrationRead:
        email = self._normalize_email(data.email)
        await self._ensure_email_available(email)

        code = await self.generate_code_verification()
        await self._send_verification_email(email, code)

        pending = await self._save_pending_registration(email, data, code)
        return PendingRegistrationRead.from_pending(pending)


    async def _ensure_email_available(self, email: str) -> None:
        if await self.repo.get_by_email(email):
            raise EmailAlreadyRegistered(email)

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