from sqlalchemy import Column, Integer, String

from app.models.country import Base


class School(Base):
    __tablename__ = "schools"

    id = Column(Integer, primary_key=True)
    school_name = Column(String(255))
    country_id = Column(Integer)
