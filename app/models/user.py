from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.models.country import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    first_name = Column(String(255))
    last_name = Column(String(255))
    email = Column(String(255))
    phone = Column(String(50))
    country_code = Column(String(10))
    user_type = Column(String(50))
    address1 = Column(String(255))
    address2 = Column(String(255))
    city = Column(String(255))
    zipcode = Column(String(20))
    country_id = Column(Integer, ForeignKey("country.id"))
    state_id = Column(Integer, ForeignKey("state.id"))
    school_id = Column(Integer, ForeignKey("schools.id"))
    graduation_country_id = Column(Integer, ForeignKey("country.id"))
    graduation_year = Column(String(10))
    exam_date = Column(DateTime)
    is_active = Column(Boolean, default=True)
    is_email_verified = Column(Boolean, default=False)
    created_at = Column(DateTime)

    wallet = relationship(
        "UserWallet",
        primaryjoin="User.id == foreign(UserWallet.user_id)",
        uselist=False,
        lazy="noload",
    )
    country = relationship(
        "Country",
        primaryjoin="User.country_id == Country.id",
        foreign_keys=[country_id],
        uselist=False,
        lazy="noload",
    )
    state = relationship(
        "State",
        primaryjoin="User.state_id == State.id",
        foreign_keys=[state_id],
        uselist=False,
        lazy="noload",
    )
    graduation_country = relationship(
        "Country",
        primaryjoin="User.graduation_country_id == Country.id",
        foreign_keys=[graduation_country_id],
        uselist=False,
        lazy="noload",
    )
    school = relationship(
        "School",
        primaryjoin="User.school_id == School.id",
        foreign_keys=[school_id],
        uselist=False,
        lazy="noload",
    )
    user_meta = relationship(
        "UserMeta",
        primaryjoin="User.id == foreign(UserMeta.user_id)",
        uselist=False,
        lazy="noload",
    )
