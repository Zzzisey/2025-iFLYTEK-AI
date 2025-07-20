from app.core.database import Base
import enum
from .job_tag import job_tag
from sqlalchemy import (
    Integer, Column, DateTime, DECIMAL, Enum, ForeignKey, Index,
    String, Text, CHAR, CheckConstraint, Table, BigInteger
)
from sqlalchemy.orm import declarative_base, relationship


class EducationLevel(str, enum.Enum):
    associate = "associate"
    bachelor  = "bachelor"
    master    = "master"
    doctor    = "doctor"
    none_     = "none"


class JobStatus(enum.Enum):
    TO_DELIVER = '待投递'
    INITIAL_SCREENING = '初筛中'
    WRITTEN_TEST = '笔试中'
    INTERVIEW_1 = '一面中'
    INTERVIEW_2 = '二面中'
    INTERVIEW_N = 'n面中'
    OFFER = 'offer'
    SCREENING_FAILED = '初筛挂'
    TEST_FAILED = '笔试挂'
    INTERVIEW_1_FAILED = '一面挂'
    INTERVIEW_2_FAILED = '二面挂'
    INTERVIEW_N_FAILED = 'n面挂'


class Job(Base):
    __tablename__ = "job"

    id               = Column(Integer, primary_key=True)
    enterprise_id    = Column(BigInteger, ForeignKey("enterprise.id"), nullable=False)
    folder_id        = Column(BigInteger, ForeignKey("folder.id"), nullable=False)
    user_id          = Column(Integer, ForeignKey("users.id"),   nullable=False)

    position_name    = Column(String(100), nullable=False)
    workplace        = Column(String(100), nullable=True)

    min_salary       = Column(Integer, nullable=True)
    max_salary       = Column(Integer, nullable=True)

    education_level  = Column(Enum(EducationLevel), nullable=True)
    education_special= Column(String(100))

    responsibilities = Column(Text, nullable=False)
    requirement      = Column(Text, nullable=False)

    status           = Column(Enum(JobStatus), default=JobStatus.TO_DELIVER, nullable=True)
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
