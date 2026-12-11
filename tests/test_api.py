import os
import jwt
import pytest
from datetime import datetime, timedelta, timezone


def test_piazza_workflow(client, clock):
    users = {
        "olga": "olga@example.com",
        "nick": "nick@example.com",
        "mary": "mary@example.com",
        "nestor": "nestor@example.com"
    }

    password = "PiazzaTestPassword123!"
    tokens = {}
    headers = {}

    # TC01 - Register four users
    for name, email in users.items():
        response = client.post(
            "/auth/register",
            json={
                "email": email,
                "password": password
            }
        )

        assert response.status_code == 201, response.text
        assert response.json()["email"] == email
        assert "hashed_password" not in response.json()
        assert "password" not in response.json()

    # TC02 - Login and obtain access tokens
    for name, email in users.items():
        response = client.post(
            "/auth/login",
            json={
                "email": email,
                "password": password
            }
        )

        assert response.status_code == 200, response.text

        data = response.json()

        assert "access_token" in data
        assert data["token_type"].lower() == "bearer"

        tokens[name] = data["access_token"]

        headers[name] = {
            "Authorization": f"Bearer {tokens[name]}"
        }

    # TC03 - Reject unauthenticated access
    response = client.get("/posts")

    assert response.status_code == 401, response.text


    # Prepare expiry timestamps
    now = datetime(2027, 1, 1, 12, 0, tzinfo=timezone.utc)
    tech_expiry = (now + timedelta(hours=24)).isoformat()
    health_expiry = (now + timedelta(hours=1)).isoformat()

    # TC04-TC06 - Create three Tech posts
    post_ids = {}

    for name in ["olga", "nick", "mary"]:
        response = client.post(
            "/posts",
            headers=headers[name],
            json={
                "title": f"{name.title()}'s Tech post",
                "body": "Discussion about technology",
                "topics": ["Tech"],
                "expires_at": tech_expiry
            }
        )

        assert response.status_code == 201, response.text
        post_ids[name] = response.json()["id"]

    # TC07 - Browse Tech posts
    response = client.get(
        "/posts",
        headers=headers["olga"],
        params={"topic": "Tech"}
    )

    assert response.status_code == 200, response.text
    posts = response.json()
    assert len(posts) == 3
    assert {post["id"] for post in posts} == set(post_ids.values())

    for post in posts:
        assert post["likes"] == 0
        assert post["dislikes"] == 0
        assert post["comments"] == []

    # TC08 - Nick and Olga like Mary's post
    for name in ["nick", "olga"]:
        response = client.put(
            f"/posts/{post_ids['mary']}/reaction",
            headers=headers[name],
            json={"value": "like"}
        )

        assert response.status_code == 200, response.text

    # TC09 - Nestor likes Nick's post
    response = client.put(
        f"/posts/{post_ids['nick']}/reaction",
        headers=headers["nestor"],
        json={"value": "like"}
    )

    assert response.status_code == 200, response.text

    # Nestor dislikes Mary's post
    response = client.put(
        f"/posts/{post_ids['mary']}/reaction",
        headers=headers["nestor"],
        json={"value": "dislike"}
    )

    assert response.status_code == 200, response.text

    # TC10 - Verify reaction counts
    response = client.get(
        f"/posts/{post_ids['mary']}",
        headers=headers["olga"]
    )

    assert response.status_code == 200, response.text
    mary_post = response.json()
    assert mary_post["likes"] == 2
    assert mary_post["dislikes"] == 1

    response = client.get(
        f"/posts/{post_ids['nick']}",
        headers=headers["olga"]
    )

    assert response.status_code == 200, response.text
    nick_post = response.json()
    assert nick_post["likes"] == 1
    assert nick_post["dislikes"] == 0

    # TC11 - Mary cannot react to her own post
    response = client.put(
        f"/posts/{post_ids['mary']}/reaction",
        headers=headers["mary"],
        json={"value": "like"}
    )

    assert response.status_code == 403, response.text

    # TC12 - Nick and Olga each add two comments
    for name in ["nick", "olga"]:
        for number in range(1, 3):
            response = client.post(
                f"/posts/{post_ids['mary']}/comments",
                headers=headers[name],
                json={
                    "body": f"Comment {number} from {name}"
                }
            )

            assert response.status_code == 201, response.text

    # TC13 - Verify comments and reaction counts
    response = client.get(
        "/posts",
        headers=headers["olga"],
        params={"topic": "Tech"}
    )

    assert response.status_code == 200, response.text

    posts = {
        post["id"]: post
        for post in response.json()
    }

    assert len(posts) == 3

    mary_post = posts[post_ids["mary"]]
    nick_post = posts[post_ids["nick"]]
    olga_post = posts[post_ids["olga"]]

    assert mary_post["likes"] == 2
    assert mary_post["dislikes"] == 1
    assert len(mary_post["comments"]) == 4

    assert nick_post["likes"] == 1
    assert nick_post["dislikes"] == 0
    assert len(nick_post["comments"]) == 0

    assert olga_post["likes"] == 0
    assert olga_post["dislikes"] == 0
    assert len(olga_post["comments"]) == 0

    expected_comments = {
        "Comment 1 from nick",
        "Comment 2 from nick",
        "Comment 1 from olga",
        "Comment 2 from olga"
    }

    actual_comments = {
        comment["body"]
        for comment in mary_post["comments"]
    }

    assert actual_comments == expected_comments

    # TC14 - Nestor creates a Health post
    response = client.post(
        "/posts",
        headers=headers["nestor"],
        json={
            "title": "Public health discussion",
            "body": "Discussion about public health",
            "topics": ["Health"],
            "expires_at": health_expiry
        }
    )

    assert response.status_code == 201, response.text
    health_post_id = response.json()["id"]

    # TC15 - Browse Health posts
    response = client.get(
        "/posts",
        headers=headers["mary"],
        params={"topic": "Health"}
    )

    assert response.status_code == 200, response.text

    health_posts = response.json()

    assert len(health_posts) == 1
    assert health_posts[0]["id"] == health_post_id
    assert health_posts[0]["status"] == "Live"

    # TC16 - Mary comments on the live Health post
    response = client.post(
        f"/posts/{health_post_id}/comments",
        headers=headers["mary"],
        json={"body": "An important public health discussion"}
    )

    assert response.status_code == 201, response.text

    # TC17 - Advance time and reject expired reaction
    clock(hours=1)

    response = client.put(
        f"/posts/{health_post_id}/reaction",
        headers=headers["mary"],
        json={"value": "like"}
    )

    assert response.status_code == 409, response.text

    # Verify expired posts also reject new comments
    response = client.post(
        f"/posts/{health_post_id}/comments",
        headers=headers["mary"],
        json={"body": "Comment after expiry"}
    )

    assert response.status_code == 409, response.text

    # TC18 - Expired Health post remains readable
    response = client.get(
        f"/posts/{health_post_id}",
        headers=headers["mary"]
    )

    assert response.status_code == 200, response.text

    expired_post = response.json()

    assert expired_post["status"] == "Expired"
    assert expired_post["likes"] == 0
    assert expired_post["dislikes"] == 0
    assert len(expired_post["comments"]) == 1

    assert expired_post["comments"][0]["body"] == (
        "An important public health discussion"
    )

    # TC19 - No expired Sport posts
    response = client.get(
        "/posts",
        headers=headers["olga"],
        params={
            "topic": "Sport",
            "status": "Expired"
        }
    )

    assert response.status_code == 200, response.text
    assert response.json() == []

    # TC20 - Mary's post is the most active Tech post
    response = client.get(
        "/topics/Tech/most-active",
        headers=headers["nestor"]
    )

    assert response.status_code == 200, response.text

    most_active = response.json()

    assert len(most_active) == 1
    assert most_active[0]["id"] == post_ids["mary"]
    assert most_active[0]["likes"] == 2
    assert most_active[0]["dislikes"] == 1
    assert most_active[0]["status"] == "Live"


def test_duplicate_registration(client):
    credentials = {
        "email": "duplicate@example.com",
        "password": "PiazzaTestPassword123!"
    }

    response = client.post("/auth/register", json=credentials)
    assert response.status_code == 201, response.text

    response = client.post("/auth/register", json=credentials)
    assert response.status_code == 409, response.text


def test_incorrect_login(client):
    credentials = {
        "email": "login@example.com",
        "password": "PiazzaTestPassword123!"
    }

    response = client.post("/auth/register", json=credentials)
    assert response.status_code == 201, response.text

    response = client.post(
        "/auth/login",
        json={
            "email": credentials["email"],
            "password": "IncorrectPassword123!"
        }
    )

    assert response.status_code == 401, response.text


def test_invalid_token(client):
    response = client.get(
        "/posts",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401, response.text


def test_expired_token(client):
    credentials = {
        "email": "expired@example.com",
        "password": "PiazzaTestPassword123!"
    }

    response = client.post("/auth/register", json=credentials)
    assert response.status_code == 201, response.text

    response = client.post("/auth/login", json=credentials)
    assert response.status_code == 200, response.text

    token = response.json()["access_token"]
    secret = os.environ["JWT_SECRET_KEY"]

    payload = jwt.decode(
        token,
        secret,
        algorithms=["HS256"]
    )

    payload["exp"] = datetime.now(timezone.utc) - timedelta(hours=1)

    expired_token = jwt.encode(
        payload,
        secret,
        algorithm="HS256"
    )

    response = client.get(
        "/posts",
        headers={
            "Authorization": f"Bearer {expired_token}"
        }
    )

    assert response.status_code == 401, response.text


@pytest.fixture
def authenticated_headers(client):
    credentials = {
        "email": "validation@example.com",
        "password": "PiazzaTestPassword123!"
    }

    response = client.post(
        "/auth/register",
        json=credentials
    )

    assert response.status_code == 201, response.text

    response = client.post(
        "/auth/login",
        json=credentials
    )

    assert response.status_code == 200, response.text

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


@pytest.mark.parametrize(
    "field,value",
    [
        ("title", ""),
        ("title", "   "),
        ("body", ""),
        ("body", "   "),
        ("topics", []),
        ("topics", ["Science"]),
        ("expires_at", "2026-12-31T12:00:00Z"),
        ("expires_at", "2027-01-02T12:00:00")
    ]
)
def test_invalid_post_input(
    client, clock, authenticated_headers, field, value
):
    post_data = {
        "title": "Validation test",
        "body": "Testing invalid post inputs",
        "topics": ["Tech"],
        "expires_at": "2027-01-02T12:00:00Z"
    }

    post_data[field] = value

    response = client.post(
        "/posts",
        headers=authenticated_headers,
        json=post_data
    )

    assert response.status_code == 422, response.text


def test_invalid_topic(client, authenticated_headers):
    response = client.get(
        "/posts",
        headers=authenticated_headers,
        params={"topic": "Science"}
    )

    assert response.status_code == 422, response.text


def test_invalid_status(client, authenticated_headers):
    response = client.get(
        "/posts",
        headers=authenticated_headers,
        params={"status": "Unknown"}
    )

    assert response.status_code == 422, response.text


def test_missing_post(client, authenticated_headers):
    response = client.get(
        "/posts/999999",
        headers=authenticated_headers
    )

    assert response.status_code == 404, response.text    


@pytest.fixture
def live_post(client, clock, authenticated_headers):
    response = client.post(
        "/posts",
        headers=authenticated_headers,
        json={
            "title": "API testing post",
            "body": "Testing Piazza business rules",
            "topics": ["Tech"],
            "expires_at": "2027-01-02T12:00:00Z"
        }
    )

    assert response.status_code == 201, response.text

    return response.json()["id"]

@pytest.fixture
def reader_headers(client):
    credentials = {
        "email": "reader@example.com",
        "password": "PiazzaTestPassword123!"
    }

    response = client.post(
        "/auth/register",
        json=credentials
    )

    assert response.status_code == 201, response.text

    response = client.post(
        "/auth/login",
        json=credentials
    )

    assert response.status_code == 200, response.text

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}

def test_invalid_reaction(client, live_post, reader_headers):
    response = client.put(
        f"/posts/{live_post}/reaction",
        headers=reader_headers,
        json={"value": "invalid"}
    )

    assert response.status_code == 422, response.text

@pytest.mark.parametrize("body", ["", "   "])
def test_empty_comment(
    client, live_post, authenticated_headers, body
):
    response = client.post(
        f"/posts/{live_post}/comments",
        headers=authenticated_headers,
        json={"body": body}
    )

    assert response.status_code == 422, response.text

def test_multiple_topics(client, clock, authenticated_headers):
    response = client.post(
        "/posts",
        headers=authenticated_headers,
        json={
            "title": "Technology and health",
            "body": "Technology applications in healthcare",
            "topics": ["Tech", "Health"],
            "expires_at": "2027-01-02T12:00:00Z"
        }
    )

    assert response.status_code == 201, response.text

    post_id = response.json()["id"]

    for topic in ["Tech", "Health"]:
        response = client.get(
            "/posts",
            headers=authenticated_headers,
            params={"topic": topic}
        )

        assert response.status_code == 200, response.text

        posts = response.json()

        assert any(post["id"] == post_id for post in posts)

def test_author_can_comment(
    client, live_post, authenticated_headers
):
    response = client.post(
        f"/posts/{live_post}/comments",
        headers=authenticated_headers,
        json={"body": "Author commenting on own post"}
    )

    assert response.status_code == 201, response.text

    response = client.get(
        f"/posts/{live_post}",
        headers=authenticated_headers
    )

    assert response.status_code == 200, response.text
    assert len(response.json()["comments"]) == 1

    assert response.json()["comments"][0]["body"] == (
        "Author commenting on own post"
    )

def test_api_reaction_transitions(
    client, live_post, reader_headers
):
    transitions = [
        ("like", 1, 0),
        ("like", 1, 0),
        ("dislike", 0, 1),
        ("dislike", 0, 1),
        ("like", 1, 0)
    ]

    for value, expected_likes, expected_dislikes in transitions:
        response = client.put(
            f"/posts/{live_post}/reaction",
            headers=reader_headers,
            json={"value": value}
        )

        assert response.status_code == 200, response.text

        data = response.json()

        assert data["likes"] == expected_likes
        assert data["dislikes"] == expected_dislikes

        response = client.get(
            f"/posts/{live_post}",
            headers=reader_headers
        )

        assert response.status_code == 200, response.text
        assert response.json()["likes"] == expected_likes
        assert response.json()["dislikes"] == expected_dislikes