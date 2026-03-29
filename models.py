from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    profile_type = Column(String, index=True) # Individual / Student / Farmer / MSME
    age = Column(Integer, nullable=True)
    income = Column(String, nullable=True)
    category = Column(String, nullable=True) # General / SC / ST / OBC
    state = Column(String, nullable=True)
    additional_details = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
