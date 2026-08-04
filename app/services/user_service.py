from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.auth.hashing import PasswordHasher


class DuplicateUserError(Exception):
    pass


class UserService:

    def __init__(self, repository: UserRepository):
        self.repository = repository

    def register(self, data):

        if self.repository.get_by_email(data.email):
            raise DuplicateUserError("Email already exists")

        user = User(
            first_name=data.first_name,
            last_name=data.last_name,
            email=data.email,
            hashed_password=PasswordHasher.hash(
                data.password
            ),
            role="EMPLOYEE",
        )

        return self.repository.create(user)

    def get_users(self):
        return self.repository.get_all()
