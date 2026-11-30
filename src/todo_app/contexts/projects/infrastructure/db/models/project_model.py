from sqlalchemy import CheckConstraint, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from todo_app.contexts.shared.infrastructure.db.base_model import BaseModel


class ProjectModel(BaseModel):
    __tablename__ = "projects"
    # Mirrors the constraints in migrations/versions/20261130000000_projects.sql.
    __table_args__ = (
        CheckConstraint("trim(name) <> ''", name="ck_projects_name_not_blank"),
        CheckConstraint("status IN ('active')", name="ck_projects_status"),
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="active")
