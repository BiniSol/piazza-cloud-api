from datetime import datetime, timezone
from enum import Enum
from pydantic import BaseModel, EmailStr, ConfigDict
from pydantic import Field, field_validator


class UserRegister(BaseModel):
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TopicName(str, Enum):
    POLITICS = "Politics"
    HEALTH = "Health"
    SPORT = "Sport"
    TECH = "Tech"


class PostStatus(str, Enum):
    LIVE = "Live"
    EXPIRED = "Expired"


class PostCreate(BaseModel):
    title: str
    body: str
    topics: list[TopicName] = Field(min_length=1)
    expires_at: datetime

    @field_validator("title", "body")
    @classmethod
    def validate_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Text must not be empty")
        return value

    @field_validator("expires_at")
    @classmethod
    def validate_expiry(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Expiry must include a timezone")
        return value.astimezone(timezone.utc)


class CommentResponse(BaseModel):
    id: int
    author_id: int
    body: str
    created_at: datetime


class PostResponse(BaseModel):
    id: int
    author_id: int
    title: str
    body: str
    topics: list[TopicName]
    created_at: datetime
    expires_at: datetime
    status: PostStatus
    likes: int
    dislikes: int
    comments: list[CommentResponse] 


class ReactionValue(str, Enum):
    LIKE = "like"
    DISLIKE = "dislike"


class ReactionRequest(BaseModel):
    value: ReactionValue


class ReactionResponse(BaseModel):
    likes: int
    dislikes: int     


class CommentCreate(BaseModel):
    body: str

    @field_validator("body")
    @classmethod
    def validate_body(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Comment must not be empty")
        return value