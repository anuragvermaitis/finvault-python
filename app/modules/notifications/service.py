from app.modules.notifications.models import Notification
from app.modules.notifications.repository import NotificationRepository
from app.modules.notifications.schemas import NotificationCreate
from app.modules.notifications.tasks import send_email_task
from app.modules.users.models import User


class NotificationService:
    def __init__(self, repository: NotificationRepository):
        self.repository = repository

    async def create(self, user: User, data: NotificationCreate) -> Notification:
        notification = Notification(user_id=user.id, **data.model_dump())
        await self.repository.add(notification)
        await self.repository.session.commit()
        send_email_task.delay(to=data.recipient, subject=data.subject, body=data.body)
        return notification

    async def list(self, user: User, limit: int, offset: int):
        return await self.repository.list_for_user(user.id, limit=limit, offset=offset)
