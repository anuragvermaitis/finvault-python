from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.modules.notifications.models import NotificationChannel, NotificationStatus


class NotificationCreate(BaseModel):
    recipient: EmailStr
    subject: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1)
    channel: NotificationChannel = NotificationChannel.EMAIL


class NotificationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    channel: NotificationChannel
    status: NotificationStatus
    recipient: EmailStr
    subject: str
    body: str
    sent_at: datetime | None
    created_at: datetime
