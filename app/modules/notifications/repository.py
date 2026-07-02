from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select

from app.core.repository import Repository
from app.modules.notifications.models import Notification


class NotificationRepository(Repository[Notification]):
    model = Notification

    async def list_for_user(
        self, user_id: UUID, *, limit: int = 50, offset: int = 0
    ) -> Sequence[Notification]:
        result = await self.session.scalars(
            select(Notification)
            .where(Notification.user_id == user_id)
            .order_by(Notification.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return result.all()
