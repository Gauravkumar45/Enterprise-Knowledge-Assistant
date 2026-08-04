from app.auth.hashing import PasswordHasher
from app.auth.jwt import JWTService


class AuthenticationService:

    def __init__(self, repository):
        self.repository = repository

    def login(self, email, password):

        user = self.repository.get_by_email(email)

        if user is None:
            raise ValueError("Invalid credentials")

        if not user.is_active:
            raise ValueError("Inactive user")

        if not PasswordHasher.verify(
            password,
            user.hashed_password,
        ):
            raise ValueError("Invalid credentials")

        token = JWTService.create_access_token(
            {
                "sub": str(user.id),
                "role": user.role,
            }
        )

        return token
