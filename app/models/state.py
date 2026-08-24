from sqlalchemy import Column, Integer, String

from app.models.country import Base


class State(Base):
    __tablename__ = "state"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer)
    state_name = Column(String(255))
    abbreviation = Column(String(10))
