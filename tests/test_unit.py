from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Comment
from models import Topic
from schemas import TopicName
import pytest
from models import User, Reaction
from schemas import ReactionRequest
from datetime import datetime, timezone, timedelta
import main
from models import Post

def test_controllable_clock(clock):
    initial_time = main.get_current_time()

    assert initial_time == datetime(
        2027, 1, 1, 12, 0, tzinfo=timezone.utc
    )

    clock(minutes=10)

    assert main.get_current_time() == initial_time + timedelta(minutes=10)


def test_expiry_before_boundary():
    expiry = datetime(2027, 1, 1, 12, 0, tzinfo=timezone.utc)
    post = Post(expires_at=expiry)

    now = expiry - timedelta(seconds=1)

    assert main.get_post_status(post, now) == "Live"


def test_expiry_at_boundary():
    expiry = datetime(2027, 1, 1, 12, 0, tzinfo=timezone.utc)
    post = Post(expires_at=expiry)

    assert main.get_post_status(post, expiry) == "Expired"


def test_expiry_after_boundary():
    expiry = datetime(2027, 1, 1, 12, 0, tzinfo=timezone.utc)
    post = Post(expires_at=expiry)

    now = expiry + timedelta(seconds=1)

    assert main.get_post_status(post, now) == "Expired"   


@pytest.fixture
def reaction_setup(test_session_factory, clock):
    db = test_session_factory()
    author = User(
        email="author@example.com",
        hashed_password="test-hash"
    )
    reader = User(
        email="reader@example.com",
        hashed_password="test-hash"
    )
    db.add_all([author, reader])
    db.flush()

    post = Post(
        author_id=author.id,
        title="Reaction test",
        body="Testing reaction transitions",
        created_at=main.get_current_time(),
        expires_at=main.get_current_time() + timedelta(hours=1)
    )

    db.add(post)
    db.commit()

    try:
        yield db, post, reader
    finally:
        db.close()

def test_first_like(reaction_setup):
        db, post, reader = reaction_setup

        result = main.react_to_post(
        post_id=post.id,
        data=ReactionRequest(value="like"),
        db=db,
        current_user=reader
    )

        assert result.likes == 1
        assert result.dislikes == 0


def test_first_dislike(reaction_setup):
    db, post, reader = reaction_setup

    result = main.react_to_post(
        post_id=post.id,
        data=ReactionRequest(value="dislike"),
        db=db,
        current_user=reader
    )

    assert result.likes == 0
    assert result.dislikes == 1


def test_repeated_like(reaction_setup):
    db, post, reader = reaction_setup

    main.react_to_post(
        post_id=post.id,
        data=ReactionRequest(value="like"),
        db=db,
        current_user=reader
    )

    result = main.react_to_post(
        post_id=post.id,
        data=ReactionRequest(value="like"),
        db=db,
        current_user=reader
    )

    assert result.likes == 1
    assert result.dislikes == 0


def test_repeated_dislike(reaction_setup):
    db, post, reader = reaction_setup

    main.react_to_post(
        post_id=post.id,
        data=ReactionRequest(value="dislike"),
        db=db,
        current_user=reader
    )

    result = main.react_to_post(
        post_id=post.id,
        data=ReactionRequest(value="dislike"),
        db=db,
        current_user=reader
    )

    assert result.likes == 0
    assert result.dislikes == 1


def test_like_to_dislike(reaction_setup):
    db, post, reader = reaction_setup

    main.react_to_post(
        post_id=post.id,
        data=ReactionRequest(value="like"),
        db=db,
        current_user=reader
    )

    result = main.react_to_post(
        post_id=post.id,
        data=ReactionRequest(value="dislike"),
        db=db,
        current_user=reader
    )

    assert result.likes == 0
    assert result.dislikes == 1


def test_dislike_to_like(reaction_setup):
    db, post, reader = reaction_setup

    main.react_to_post(
        post_id=post.id,
        data=ReactionRequest(value="dislike"),
        db=db,
        current_user=reader
    )

    result = main.react_to_post(
        post_id=post.id,
        data=ReactionRequest(value="like"),
        db=db,
        current_user=reader
    )

    assert result.likes == 1
    assert result.dislikes == 0

def test_ranking_no_live_posts(test_session_factory):
    with test_session_factory() as db:
        result = main.get_most_active_post(
            topic=main.TopicName("Tech"),
            db=db,
            current_user=User()
        )

        assert result == []


@pytest.fixture
def ranking_setup(test_session_factory, clock):
    db = test_session_factory()

    try:
        author = User(
            email="ranking-author@example.com",
            hashed_password="test-hash"
        )

        reader = User(
            email="ranking-reader@example.com",
            hashed_password="test-hash"
        )

        db.add_all([author, reader])
        db.flush()

        topic = db.query(Topic).filter_by(name="Tech").one()

        now = main.get_current_time()

        post1 = Post(
            author_id=author.id,
            title="First post",
            body="Ranking test",
            created_at=now,
            expires_at=now + timedelta(hours=1)
        )

        post2 = Post(
            author_id=author.id,
            title="Second post",
            body="Ranking test",
            created_at=now - timedelta(minutes=10),
            expires_at=now + timedelta(hours=1)
        )

        post1.topics.append(topic)
        post2.topics.append(topic)

        db.add_all([post1, post2])
        db.commit()

        yield db, post1, post2, reader

    finally:
        db.close()

def test_ranking_zero_reactions(ranking_setup):
    db, post1, post2, reader = ranking_setup

    result = main.get_most_active_post(
        topic=TopicName("Tech"),
        db=db,
        current_user=reader
    )

    assert len(result) == 1
    assert result[0].id == post1.id
    assert result[0].likes == 0
    assert result[0].dislikes == 0


def test_ranking_highest_score(ranking_setup):
    db, post1, post2, reader = ranking_setup

    db.add(Reaction(
        post_id=post2.id,
        user_id=reader.id,
        value="like"
    ))
    db.commit()

    result = main.get_most_active_post(
        topic=TopicName("Tech"),
        db=db,
        current_user=reader
    )

    assert len(result) == 1
    assert result[0].id == post2.id


def test_ranking_newest_post(ranking_setup):
    db, post1, post2, reader = ranking_setup

    db.add_all([
        Reaction(
            post_id=post1.id,
            user_id=reader.id,
            value="like"
        ),
        Reaction(
            post_id=post2.id,
            user_id=reader.id,
            value="dislike"
        )
    ])
    db.commit()

    result = main.get_most_active_post(
        topic=TopicName("Tech"),
        db=db,
        current_user=reader
    )

    assert len(result) == 1
    assert result[0].id == post1.id


def test_ranking_lowest_id(ranking_setup):
    db, post1, post2, reader = ranking_setup

    post1.created_at = post2.created_at
    db.commit()

    result = main.get_most_active_post(
        topic=TopicName("Tech"),
        db=db,
        current_user=reader
    )

    assert len(result) == 1
    assert result[0].id == min(post1.id, post2.id)


def test_ranking_excludes_expired(ranking_setup):
    db, post1, post2, reader = ranking_setup

    post1.expires_at = main.get_current_time()

    db.add(Reaction(
        post_id=post1.id,
        user_id=reader.id,
        value="like"
    ))
    db.commit()

    result = main.get_most_active_post(
        topic=TopicName("Tech"),
        db=db,
        current_user=reader
    )

    assert len(result) == 1
    assert result[0].id == post2.id


def test_database_persistence(test_engine, clock):
    database_url = test_engine.url

    Session = sessionmaker(bind=test_engine)

    with Session() as db:
        author = User(
            email="persistence-author@example.com",
            hashed_password="test-hash"
        )

        reader = User(
            email="persistence-reader@example.com",
            hashed_password="test-hash"
        )

        db.add_all([author, reader])
        db.flush()

        topic = db.query(Topic).filter_by(name="Tech").one()

        now = main.get_current_time()

        post = Post(
            author_id=author.id,
            title="Persistent post",
            body="Testing SQLite persistence",
            created_at=now,
            expires_at=now + timedelta(hours=24)
        )

        post.topics.append(topic)

        db.add(post)
        db.flush()

        reaction = Reaction(
            post_id=post.id,
            user_id=reader.id,
            value="like"
        )

        comment = Comment(
            post_id=post.id,
            author_id=reader.id,
            body="Persistent comment",
            created_at=now
        )

        db.add_all([reaction, comment])
        db.commit()

        post_id = post.id
        author_id = author.id

    # Close existing database connections
    test_engine.dispose()

    # Reopen the same SQLite database
    reopened_engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False}
    )

    ReopenedSession = sessionmaker(bind=reopened_engine)

    try:
        with ReopenedSession() as db:
            saved_user = db.get(User, author_id)
            saved_post = db.get(Post, post_id)

            assert saved_user is not None
            assert saved_user.email == (
                "persistence-author@example.com"
            )

            assert saved_post is not None
            assert saved_post.title == "Persistent post"
            assert saved_post.body == "Testing SQLite persistence"

            assert len(saved_post.topics) == 1
            assert saved_post.topics[0].name == "Tech"

            assert len(saved_post.reactions) == 1
            assert saved_post.reactions[0].value == "like"

            assert len(saved_post.comments) == 1
            assert saved_post.comments[0].body == (
                "Persistent comment"
            )

    finally:
        reopened_engine.dispose()