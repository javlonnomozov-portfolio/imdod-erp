from db import get_session
from models import User

def register_user(username: str, password: str):
    with get_session() as session:
        admin_exists = session.query(User.id).filter(
            User.role == 'admin'
        ).first()

        role = 'admin' if not admin_exists else 'user'

        user = User(
            username=username,
            password_hash=hash_password(password),
            role=role
        )

        session.add(user)
        return user
