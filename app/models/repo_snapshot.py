from datetime import datetime
from sqlalchemy import ForeignKey, Text, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class RepoSnapshot(Base):
    __tablename__ = "repo_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("runs.id"), index=True)
    workspace_path: Mapped[str] = mapped_column(String(255))
    summary_json: Mapped[str] = mapped_column(Text, default="{}")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
