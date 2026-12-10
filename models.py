from datetime import datetime
from database import Base
from sqlalchemy import Integer, String, Text, DateTime, ForeignKey, UniqueConstraint, CheckConstraint, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship 


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)


class Post(Base):
    __tablename__ = "posts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class Topic(Base):
    __tablename__ = "topics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)


post_topics = Table(
    "post_topics",
    Base.metadata,
    Column("post_id", ForeignKey("posts.id"), primary_key=True),
    Column("topic_id", ForeignKey("topics.id"), primary_key=True),
)


class Reaction(Base):
    __tablename__ = "reactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    value: Mapped[str] = mapped_column(String, nullable=False)

    __table_args__ = (
        UniqueConstraint("post_id", "user_id"),
        CheckConstraint("value IN ('like', 'dislike')"),
    )


class Comment(Base):
    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id"), nullable=False)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


    # Database relationships 

User.posts = relationship("Post", back_populates="author")
User.reactions = relationship("Reaction", back_populates="user")
User.comments = relationship("Comment", back_populates="author")

Post.author = relationship("User", back_populates="posts")
Post.topics = relationship("Topic", secondary=post_topics, back_populates="posts")
Post.reactions = relationship("Reaction", back_populates="post")
Post.comments = relationship("Comment", back_populates="post")

Topic.posts = relationship("Post", secondary=post_topics, back_populates="topics")

Reaction.post = relationship("Post", back_populates="reactions")
Reaction.user = relationship("User", back_populates="reactions")

Comment.post = relationship("Post", back_populates="comments")
Comment.author = relationship("User", back_populates="comments")