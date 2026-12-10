from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database import get_db
from models import User
from schemas import UserRegister, UserLogin, UserResponse, TokenResponse
from security import hash_password, verify_password, create_access_token
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jwt.exceptions import InvalidTokenError
from security import decode_access_token
from datetime import datetime, timezone
from models import Post, Topic
from schemas import PostCreate, PostResponse, CommentResponse
from schemas import TopicName, PostStatus

app = FastAPI(
    title="Piazza API",
    description="Discussion platform backend",
    version="0.1.0"
)

@app.get("/hello")
def hello():
    return {"message": "Hello world!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/auth/register", response_model=UserResponse, status_code=201)
def register(data: UserRegister, db: Session = Depends(get_db)):
    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
    )

    db.add(user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email already registered",
        )

    db.refresh(user)
    return user   


@app.post("/auth/login", response_model=TokenResponse)
def login(data: UserLogin, db: Session = Depends(get_db)):
    user = db.scalar(
        select(User).where(User.email == data.email)
    )

    if user is None or not verify_password(
        data.password, user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
    }


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    error = HTTPException(
        status_code=401,
        detail="Invalid or missing access token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise error

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
    except (InvalidTokenError, ValueError, TypeError, KeyError):
        raise error

    user = db.get(User, user_id)

    if user is None:
        raise error

    return user


def get_current_time():
    return datetime.now(timezone.utc)


@app.post("/posts", response_model=PostResponse, status_code=201)
def create_post(
    data: PostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    created_at = get_current_time()

    if data.expires_at <= created_at:
        raise HTTPException(
            status_code=422,
            detail="Expiry must be later than creation time",
        )

    topic_names = list(dict.fromkeys(t.value for t in data.topics))

    topics = db.scalars(
        select(Topic).where(Topic.name.in_(topic_names))
    ).all()

    if len(topics) != len(topic_names):
        raise HTTPException(
            status_code=422,
            detail="Invalid or unavailable topic",
        )

    post = Post(
        author_id=current_user.id,
        title=data.title,
        body=data.body,
        created_at=created_at,
        expires_at=data.expires_at,
        topics=topics,
    )

    db.add(post)
    db.commit()
    db.refresh(post)

    return PostResponse(
        id=post.id,
        author_id=post.author_id,
        title=post.title,
        body=post.body,
        topics=[topic.name for topic in post.topics],
        created_at=created_at,
        expires_at=data.expires_at,
        status="Live",
        likes=0,
        dislikes=0,
        comments=[],
    )


def as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def get_post_status(post: Post, now: datetime) -> str:
    if now >= as_utc(post.expires_at):
        return "Expired"
    return "Live"


def build_post_response(post: Post, now: datetime) -> PostResponse:
    return PostResponse(
        id=post.id,
        author_id=post.author_id,
        title=post.title,
        body=post.body,
        topics=[topic.name for topic in post.topics],
        created_at=as_utc(post.created_at),
        expires_at=as_utc(post.expires_at),
        status=get_post_status(post, now),
        likes=sum(r.value == "like" for r in post.reactions),
        dislikes=sum(r.value == "dislike" for r in post.reactions),
        comments=[
            CommentResponse(
                id=c.id,
                author_id=c.author_id,
                body=c.body,
                created_at=as_utc(c.created_at),
            )
            for c in post.comments
        ],
    )


@app.get("/posts", response_model=list[PostResponse])
def browse_posts(
    topic: TopicName | None = None,
    status: PostStatus | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    statement = select(Post)

    if topic is not None:
        statement = statement.where(
            Post.topics.any(Topic.name == topic.value)
        )

    posts = db.scalars(statement.order_by(Post.id)).all()
    now = get_current_time()

    return [
        build_post_response(post, now)
        for post in posts
        if status is None or get_post_status(post, now) == status.value
    ]


@app.get("/posts/{post_id}", response_model=PostResponse)
def get_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    post = db.get(Post, post_id)

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found",
        )

    return build_post_response(post, get_current_time())


