from sqlalchemy import Column, Integer, String,Table, ForeignKey
from app.core.database import Base

job_tag = Table(
    "job_tag",
    Base.metadata,
    Column("job_id",  Integer, ForeignKey("job.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id",  Integer, ForeignKey("tag.id", ondelete="CASCADE"), primary_key=True)
)


