from datetime import datetime, timedelta, UTC

from jose import jwt

from app.core.config import settings


class JWTService:

    @staticmethod
    def create_access_token(data: dict) -> str:
        payload = data.copy()

        expire = datetime.now(UTC) + timedelta(
            minutes=settings.access_token_expire_minutes
        )

        payload["exp"] = expire

        return jwt.encode(
            payload,
            settings.secret_key,
            algorithm=settings.algorithm,
        )
