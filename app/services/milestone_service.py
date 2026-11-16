"""Milestone (sprint) service for Taiga API operations."""

from app.core.client import TaigaClient
from app.models.milestone import (
    CreateMilestoneRequest,
    Milestone,
    UpdateMilestoneRequest,
)


class MilestoneService:
    """Service for managing Taiga milestones (sprints)."""

    def __init__(self, client: TaigaClient) -> None:
        self.client = client

    async def list_milestones(self, project_id: int, closed: bool | None = None) -> list[Milestone]:
        """List milestones in a project."""
        params: dict = {"project": project_id}
        if closed is not None:
            params["closed"] = str(closed).lower()
        data = await self.client.get("/milestones", params=params)
        return [Milestone(**m) for m in data]

    async def get_milestone(self, milestone_id: int) -> Milestone:
        """Get milestone details."""
        data = await self.client.get(f"/milestones/{milestone_id}")
        return Milestone(**data)

    async def create_milestone(self, request: CreateMilestoneRequest) -> Milestone:
        """Create a new milestone (sprint)."""
        data = await self.client.post(
            "/milestones",
            request.model_dump(exclude_none=True),
        )
        return Milestone(**data)

    async def update_milestone(
        self, milestone_id: int, request: UpdateMilestoneRequest
    ) -> Milestone:
        """Update an existing milestone (sprint)."""
        data = await self.client.patch(
            f"/milestones/{milestone_id}",
            request.model_dump(exclude_none=True),
        )
        return Milestone(**data)

    async def delete_milestone(self, milestone_id: int) -> None:
        """Delete a milestone (sprint)."""
        await self.client.delete(f"/milestones/{milestone_id}")
