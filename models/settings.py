from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String
from db import Base


class Settings(Base):
    __tablename__ = "settings"

    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    value: Mapped[str] = mapped_column(String(255), nullable=False)

    @staticmethod
    def get(session, key: str, default=None):
        obj = session.get(Settings, key)
        return obj.value if obj else default

    @staticmethod
    def set(session, key: str, value: str):
        obj = session.get(Settings, key)
        if obj:
            obj.value = value
        else:
            session.add(Settings(key=key, value=value))

    def __repr__(self) -> str:
        return f"<Settings {self.key}={self.value}>"
