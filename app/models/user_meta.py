from sqlalchemy import Column, Integer, JSON

from app.models.country import Base


class UserMeta(Base):
    __tablename__ = "user_metas"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    payload = Column(JSON)
