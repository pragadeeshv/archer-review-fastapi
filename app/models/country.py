from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class Country(Base):
    __tablename__ = "country"

    id = Column(Integer, primary_key=True)
    country_name = Column(String(255))
    iso2 = Column(String(2))
    iso3 = Column(String(3))
