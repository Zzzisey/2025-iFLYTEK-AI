from app.core.database import Base
import enum
from .job_tag import job_tag
from sqlalchemy import (
    Integer, Column, DateTime, DECIMAL, Enum, ForeignKey, Index,
    String, Text, CHAR, CheckConstraint, Table, BigInteger
)
from sqlalchemy.orm import declarative_base, relationship


class EducationLevel(enum.Enum):
    associate = "associate"
    bachelor  = "bachelor"
    master    = "master"
    doctor    = "doctor"
    none_     = "none"


class JobStatus(enum.Enum):
    TO_DELIVER = '待投递'
    INITIAL_SCREENING = '初筛中'
    WRITTEN_TEST = '笔试'
    FIRST_INTERVIEW = '一面'
    SECOND_INTERVIEW = '二面'
    NTH_INTERVIEW = 'n面'
    OFFER = 'offer'
    CLOSED = '已结束'


class Job(Base):
    __tablename__ = "job"

    id               = Column(Integer, primary_key=True)
    enterprise_id    = Column(BigInteger, ForeignKey("enterprise.id"), nullable=False)
    folder_id        = Column(BigInteger, ForeignKey("folder.id"), nullable=True)
    user_id          = Column(Integer, ForeignKey("users.id"),   nullable=False)

    position_name    = Column(String(100), nullable=False)
    workplace        = Column(String(100), nullable=False)

    min_salary       = Column(Integer, nullable=False)
    max_salary       = Column(Integer, nullable=False)

    education_level  = Column(Enum(EducationLevel), nullable=False)
    education_special= Column(String(100))

    responsibilities = Column(Text, nullable=False)
    requirement      = Column(Text, nullable=False)

    status           = Column(Enum(JobStatus), default=JobStatus.TO_DELIVER, nullable=False)
    user_comment     = Column(Text)

    created_at       = Column(DateTime,  nullable=False)
    updated_at       = Column(DateTime,  nullable=False)

    tags = relationship(
        "Tag",
        secondary=job_tag,
        back_populates="jobs",
        lazy="joined"
    )

    # 添加缺失的关系定义
    user = relationship("User", back_populates="jobs")
    enterprise = relationship("Enterprise", back_populates="jobs")
    folder = relationship("Folder", back_populates="jobs")

    __table_args__ = (
        CheckConstraint("min_salary <= max_salary", name="ck_salary_range"),
        Index('ix_job_status', 'status'),
        Index("ix_job_enterprise_status", "enterprise_id", "status"),
    )

    # 便于调试
    def __repr__(self) -> str:
        return f"<Job(id={self.id}, title='{self.position_title}')>"

