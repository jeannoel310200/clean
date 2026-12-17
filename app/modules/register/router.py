from fastapi import APIRouter,status,Depends

from app.modules.register.schema import RegisterCreate,RegisterRead
from app.modules.register.service import RegisterService

router = APIRouter(prefix="/register", tags=["register"])

@router.post(
    "/user_register",
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
async def register(payload: RegisterCreate, service: RegisterService = Depends(_get_service)):
    email_sent = await service.register(payload)
    if email_sent is None:
        user = await service.register_without_verification(payload)
        return RegisterRead.model_validate(user)
    return RegisterRead.model_validate(email_sent)