import uuid
from datetime import UTC, datetime

from yaadi.core.auth import database as auth_database
from yaadi.core.auth.errors import InvalidCredentials, InvalidSession, SignupDisabled
from yaadi.core.auth.schema import AuthResult, LoginInput, RegisterInput, RegisterResult
from yaadi.core.auth.security import (
    _DUMMY_HASH,
    generate_token,
    hash_password,
    hash_token,
    verify_password,
)
from yaadi.core.clients import Database
from yaadi.core.config import Settings
from yaadi.core.user import database as user_database
from yaadi.core.user.schema import User


def _now() -> datetime:
    return datetime.now(UTC).replace(microsecond=0)


class AuthService:
    def __init__(self, db: Database, config: Settings) -> None:
        self._db = db
        self._config = config or Settings()
        self._now = _now

    async def register(self, data: RegisterInput) -> RegisterResult:
        if self._config.signup_disabled:
            raise SignupDisabled("signup is disabled")

        async with self._db.session() as session:
            user_row = await user_database.add(
                session, email=data.email, username=data.username
            )
            user_row.password_hash = hash_password(data.password)
            await session.flush()
        return RegisterResult()

    async def login_password(self, data: LoginInput) -> AuthResult:
        async with self._db.session() as session:
            row = await user_database.get_by_email(session, email=data.email)
            if row is None or row.password_hash is None:
                verify_password(password=data.password, hash=_DUMMY_HASH)
                raise InvalidCredentials("invalid email or password")
            if not verify_password(password=data.password, hash=row.password_hash):
                raise InvalidCredentials("invalid email or password")
            token = generate_token()
            now = self._now()
            expires_at = now + self._config.session_absolute_ttl
            await auth_database.create_session(
                session,
                user_id=row.id,
                token_hash=hash_token(token),
                expires_at=expires_at,
            )
            user = User.model_validate(row)
            return AuthResult(token=token, user=user, expires_at=expires_at)

    async def authenticate(self, token: str) -> User:
        token_hash = hash_token(token)
        now = self._now()
        idle_cutoff = now - self._config.session_idle_ttl
        async with self._db.session() as session:
            session_row = await auth_database.find_valid_session(
                session, token_hash=token_hash, now=now, idle_cutoff=idle_cutoff
            )
            if session_row is None:
                raise InvalidSession("session is invalid or expired")
            last_seen = session_row.last_seen_at
            if last_seen.tzinfo is None:
                last_seen = last_seen.replace(tzinfo=UTC)
            if now - last_seen > self._config.session_touch_interval:
                await auth_database.touch_session(session, row=session_row, now=now)
        return User.model_validate(session_row.user)

    async def logout(self, token: str) -> None:
        async with self._db.session() as session:
            await auth_database.delete_session_by_token_hash(
                session, token_hash=hash_token(token)
            )

    async def logout_all(self, user_id: uuid.UUID) -> None:
        async with self._db.session() as session:
            await auth_database.delete_sessions_for_user(session, user_id=user_id)

    async def change_password(
        self, user_id: uuid.UUID, old_password: str, new_password: str
    ) -> None:
        async with self._db.session() as session:
            user_row = await user_database.get(session, user_id=user_id)
            if not user_row or user_row.password_hash is None:
                raise InvalidCredentials("invalid credentials")
            if not verify_password(old_password, user_row.password_hash):
                raise InvalidCredentials("invalid credentials")
            user_row.password_hash = hash_password(new_password)
            await session.flush()
            await auth_database.delete_sessions_for_user(session, user_id=user_id)

    async def cleanup_expired(self) -> int:
        now = self._now()
        idle_cutoff = now - self._config.session_idle_ttl
        async with self._db.session() as session:
            return await auth_database.delete_expired_sessions(
                session, now=now, idle_cutoff=idle_cutoff
            )

    async def delete_account(self, user_id: uuid.UUID, password: str) -> None:
        async with self._db.session() as session:
            user_row = await user_database.get(session, user_id=user_id)
            if not user_row or user_row.password_hash is None:
                raise InvalidCredentials("invalid credentials")
            if not verify_password(password, user_row.password_hash):
                raise InvalidCredentials("invalid credentials")
            await user_database.delete(session, row=user_row)
