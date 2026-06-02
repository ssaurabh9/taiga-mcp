"""Comment model for Taiga history entries."""

from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class Comment(BaseModel):
    """A comment on a user story, task, or issue (a history entry with comment text)."""

    model_config = ConfigDict(extra="ignore")

    id: str
    user: dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[str] = None
    comment: str = ""
    comment_html: Optional[str] = None
    delete_comment_date: Optional[str] = None
    edit_comment_date: Optional[str] = None

    @property
    def is_deleted(self) -> bool:
        return self.delete_comment_date is not None

    @property
    def author_name(self) -> str:
        return (
            self.user.get("name")
            or self.user.get("username")
            or "Unknown"
        )
