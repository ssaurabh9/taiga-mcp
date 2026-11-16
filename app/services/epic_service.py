"""Epic service for Taiga API operations."""

from typing import Optional

from app.core.client import TaigaClient
from app.models.comment import Comment
from app.models.epic import (
    CreateEpicRequest,
    Epic,
    EpicRelatedUserStory,
    UpdateEpicRequest,
)
from app.models.status import EpicStatus


class EpicService:
    """Service for managing Taiga epics."""

    def __init__(self, client: TaigaClient) -> None:
        self.client = client

    async def list_epics(
        self,
        project_id: Optional[int] = None,
        assigned_to: Optional[int] = None,
        watchers: Optional[int] = None,
        status__is_closed: Optional[bool] = None,
    ) -> list[Epic]:
        """
        List epics with optional filters.

        Args:
            project_id: Project ID (optional, omit to list across all projects)
            assigned_to: Filter by assigned user ID
            watchers: Filter by watcher user ID
            status__is_closed: Filter by closed status

        Returns:
            List of epics
        """
        params: dict = {}
        if project_id is not None:
            params["project"] = project_id
        if assigned_to is not None:
            params["assigned_to"] = assigned_to
        if watchers is not None:
            params["watchers"] = watchers
        if status__is_closed is not None:
            params["status__is_closed"] = str(status__is_closed).lower()

        data = await self.client.get("/epics", params=params)
        return [Epic(**epic) for epic in data]

    async def get_epic(self, epic_id: int) -> Epic:
        """Get epic details."""
        data = await self.client.get(f"/epics/{epic_id}")
        return Epic(**data)

    async def get_epic_by_ref(self, ref: int, project_id: int) -> Epic:
        """Get epic by reference number and project ID."""
        data = await self.client.get(
            "/epics/by_ref", params={"ref": ref, "project": project_id}
        )
        return Epic(**data)

    async def create_epic(self, request: CreateEpicRequest) -> Epic:
        """Create a new epic."""
        data = await self.client.post(
            "/epics",
            request.model_dump(exclude_none=True),
        )
        return Epic(**data)

    async def update_epic(self, epic_id: int, request: UpdateEpicRequest) -> Epic:
        """Update an existing epic."""
        data = await self.client.patch(
            f"/epics/{epic_id}",
            request.model_dump(exclude_none=True),
        )
        return Epic(**data)

    async def delete_epic(self, epic_id: int) -> None:
        """Delete an epic."""
        await self.client.delete(f"/epics/{epic_id}")

    async def list_related_user_stories(self, epic_id: int) -> list[EpicRelatedUserStory]:
        """List user stories linked to an epic."""
        data = await self.client.get(f"/epics/{epic_id}/related_userstories")
        return [EpicRelatedUserStory(**item) for item in data]

    async def add_related_user_story(
        self, epic_id: int, user_story_id: int
    ) -> EpicRelatedUserStory:
        """Link a user story to an epic."""
        data = await self.client.post(
            f"/epics/{epic_id}/related_userstories",
            {"epic": epic_id, "user_story": user_story_id},
        )
        return EpicRelatedUserStory(**data)

    async def remove_related_user_story(self, epic_id: int, user_story_id: int) -> None:
        """Remove the link between a user story and an epic."""
        await self.client.delete(
            f"/epics/{epic_id}/related_userstories/{user_story_id}"
        )

    async def get_epic_statuses(self, project_id: int) -> list[EpicStatus]:
        """Get available statuses for epics in a project."""
        data = await self.client.get("/epic-statuses", params={"project": project_id})
        return [EpicStatus(**status) for status in data]

    async def list_comments(
        self, epic_id: int, include_deleted: bool = False
    ) -> list[Comment]:
        """List comments on an epic (from its history)."""
        data = await self.client.get(f"/history/epic/{epic_id}")
        comments = [
            Comment(**entry)
            for entry in data
            if entry.get("comment")
        ]
        if not include_deleted:
            comments = [c for c in comments if not c.is_deleted]
        return comments
