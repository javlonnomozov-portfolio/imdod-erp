from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import select
from db import Base
from werkzeug.security import generate_password_hash, check_password_hash

# models.py
from sqlalchemy import select

class User(Base):
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(primary_key=True) # Telegram ID (static)
    first_name: Mapped[str] = mapped_column(nullable=True)
    username: Mapped[str] = mapped_column(unique=True, nullable=False) # Manual unique username
    password_hash: Mapped[str] = mapped_column(nullable=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    @staticmethod
    def is_username_taken(session, username):
        # Query specifically for the manual username column
        stmt = select(User).where(User.username == username)
        return session.execute(stmt).scalar() is not None

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


