from dataclasses import dataclass
from typing import TYPE_CHECKING

from todo_app.contexts.shared.domain.events.base import DomainEvent

if TYPE_CHECKING:
    from uuid import UUID


@dataclass(frozen=True, kw_only=True)
class ProjectCreated(DomainEvent):
    project_id: UUID
    project_name: str  # not `name`: DomainEvent.name is the event type name
    created_by: UUID | None
