from pydantic import BaseModel,Field,EmailStr,computed_field

from datetime import datetime

class RegisterCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=120)
    last_name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    phone: str | None = Field(default=None, max_length=30)
    gender: GenderEnum


class RegisterRead(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    first_name: str
    last_name: str
    email: str
    phone: str | None
    avatar_url: str | None
    is_verified: bool
    role: UserRole
    code_user: str | None
    profile_views: int
    created_at: datetime
    updated_at: datetime
    verified_after_forgot_password:bool
    change_email_verified:bool
    gender: GenderEnum | None

    # Champ brut utilisé uniquement pour calculer code_expires_at ci-dessous ;
    # jamais exposé tel quel dans la réponse (exclude=True).
    code_first_searched_at: datetime | None = Field(default=None, exclude=True)

    @computed_field
    @property
    def code_expires_at(self) -> datetime | None:
        if self.code_first_searched_at is None:
            return None
        return self.code_first_searched_at + CODE_SEARCH_EXPIRES_AFTER

    # Relation ORM brute, utilisée uniquement pour lire blue_badge ci-dessous ;
    # jamais exposée telle quelle (exclude=True). Nécessite que la requête
    # ait fait un selectinload(User.profile) (cf. UserRepository).
    profile: Any = Field(default=None, exclude=True)

    @computed_field
    @property
    def is_badge_verified(self) -> bool:
        """Badge bleu "compte vérifié" (KYC) — distinct de is_verified
        (email). Stocké sur Profile.blue_badge, pas sur User."""
        return bool(self.profile and self.profile.blue_badge)

    @computed_field
    @property
    def has_custom_avatar(self) -> bool:
        """Photo réellement envoyée par l'utilisateur (Profile.profile_pictures),
        par opposition à un avatar hérité de Google/Facebook. avatar_url ne
        permet pas de trancher : elle est renseignée dans les deux cas. Le
        client s'en sert pour ne proposer « Supprimer » que s'il y a quelque
        chose à supprimer."""
        return bool(self.profile and self.profile.profile_pictures)

    @computed_field
    @property
    def first_name_editable_at(self) -> datetime | None:
        """Date à partir de laquelle le prénom pourra être modifié de nouveau.
        None = modifiable maintenant (jamais changé). Permet au client de
        griser le champ au lieu d'exposer l'utilisateur à un 400.
        Indépendant du verrou définitif du badge bleu, lisible via
        is_badge_verified, et indépendant du cooldown du nom de famille
        (cf. last_name_editable_at) : les deux champs s'éditent séparément."""
        changed_at = getattr(self.profile, "updated_first_name_date", None)
        if changed_at is None:
            return None
        return changed_at + NAME_CHANGE_COOLDOWN

    @computed_field
    @property
    def last_name_editable_at(self) -> datetime | None:
        """Symétrique de first_name_editable_at, pour le nom de famille."""
        changed_at = getattr(self.profile, "updated_last_name_date", None)
        if changed_at is None:
            return None
        return changed_at + NAME_CHANGE_COOLDOWN
