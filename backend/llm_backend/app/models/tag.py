from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.core.database import Base
from .job_tag import job_tag

class Tag(Base):
    __tablename__ = "tag"
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    jobs = relationship(
        "Job",
        secondary=job_tag,
        back_populates="tags",
        lazy="raise"
    )
    def __repr__(self):
        return f"<Tag(id={self.id}, name='{self.name}')>"