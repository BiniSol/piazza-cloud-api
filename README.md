# Piazza API

## 1. Project overview

Piazza is a discussion platform backend developed using Python and FastAPI. It provides a REST API for registered users to create and browse discussion posts, organise discussions by topic, add comments and react to posts.

The application supports four topics: Politics, Health, Sport and Tech. Posts can be filtered by topic and status, and users can identify the most-active live discussions.

JWT bearer authentication protects user operations, while SQLite and SQLAlchemy provide persistent storage for user accounts, posts, topics, reactions and comments.

The application has been verified through 39 automated tests covering business rules, API integration, authentication, validation and database persistence.

The application is designed to run locally, use Docker for containerisation and deploy to Google Cloud through a virtual machine and Google Kubernetes Engine (GKE).

## 2. Technologies

- Python 3.14
- FastAPI and Uvicorn
- Pydantic and SQLAlchemy
- SQLite
- JWT authentication
- Pytest
- Docker and Docker Hub
- Google Cloud Platform
- Kubernetes

## 3. Prerequisites

Install the following tools:

- Python 3.14
- Git
- Docker
- Google Cloud SDK (`gcloud`)
- Kubernetes command-line tool (`kubectl`)

## 4. Installation

Clone the repository:

```bash
git clone https://github.com/BiniSol/piazza-cloud-api.git
cd piazza-cloud-api
```

Create and activate a virtual environment.

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS and Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Dependency versions are recorded in `requirements.txt`.

## 5. Configuration

Copy `.env.example` to `.env`.

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

**macOS and Linux:**

```bash
cp .env.example .env
```

Example configuration:

```env
DATABASE_URL=sqlite:///./data/piazza.db
JWT_SECRET_KEY=replace-with-a-secure-secret
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Generate a secure JWT secret:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Replace the `JWT_SECRET_KEY` placeholder in `.env` with the generated secret.

The `DATABASE_URL` variable defines the SQLite database location.

The `ACCESS_TOKEN_EXPIRE_MINUTES` variable sets the JWT access token validity period to 30 minutes.

Keep `.env.example` in version control, but do not commit `.env`, real secrets or database files.

## 6. Database

The application uses SQLite with SQLAlchemy to store users, posts, topics, reactions and comments.

The database is stored at `./data/piazza.db` locally.

For Docker and GKE deployments, the database will be stored at `/app/data/piazza.db` using persistent storage.

The database connection is configured through the DATABASE_URL environment variable.

Database persistence has been verified by closing and reopening the same temporary SQLite database during automated testing.

## 7. Running and testing

Start the local application:

```bash
python -m uvicorn main:app --reload --env-file .env
```

Local application addresses:

- API: `http://127.0.0.1:8000`
- API documentation: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

### Automated testing

Run all automated tests:

```bash
python -m pytest
```

Run tests with detailed output:

```bash
python -m pytest -v
```

The application uses pytest and FastAPI TestClient for business rule and API integration testing.

Tests use isolated SQLite databases and a controllable clock for expiry testing. They do not require cloud credentials or a deployed application.

Testing covers:

- Required TC01-TC20 integration scenarios.
- User registration and authentication.
- Invalid and expired JWT tokens.
- Request validation and error responses.
- Post creation and topic filtering.
- Post expiry boundaries.
- Reaction transitions and repeated reactions.
- Comments and expired post restrictions.
- Most-active post ranking and tie-breaking.
- Multiple-topic posts.
- Database persistence.

### Test results

| Result | Total |
|---|---:|
| Passed | 39 |
| Failed | 0 |
| Total | 39 |
| Pass rate | 100% |

### Test documentation

- [Test matrix](test-matrix.md)
- [Test execution results](test-results.txt)

Save detailed test evidence using Windows PowerShell:

```powershell
python -m pytest -v | Tee-Object -FilePath test-results.txt
```

## 8. API overview

The application implements the following nine endpoints:

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a user |
| POST | `/auth/login` | User login |
| POST | `/posts` | Create a post |
| GET | `/posts` | Browse posts |
| GET | `/posts/{post_id}` | Retrieve a post |
| PUT | `/posts/{post_id}/reaction` | Add or change a reaction |
| POST | `/posts/{post_id}/comments` | Add a comment |
| GET | `/topics/{topic}/most-active` | Find the most-active post |
| GET | `/health` | Health check |

Protected endpoints require a valid JWT bearer token:

```http
Authorization: Bearer <token>
```

Registration, login, health checks and API documentation are publicly accessible.

### Login example

Request:

```json
{
  "email": "biniyam@example.com",
  "password": "example-test-password"
}
```

Response:

```json
{
  "access_token": "<jwt-access-token>",
  "token_type": "bearer"
}
```

### Create post example

Request:

```json
{
  "title": "Cloud computing discussion",
  "body": "What are the advantages of containers?",
  "topics": ["Tech"],
  "expires_at": "2027-06-01T12:00:00Z"
}
```

Response:

```json
{
  "id": 1,
  "author": "biniyam@example.com",
  "title": "Cloud computing discussion",
  "body": "What are the advantages of containers?",
  "topics": ["Tech"],
  "created_at": "2027-05-01T10:00:00Z",
  "expires_at": "2027-06-01T12:00:00Z",
  "status": "Live",
  "likes": 0,
  "dislikes": 0,
  "comments": []
}
```

### Browse posts

Posts can be filtered by topic and status.

Example:

```http
GET /posts?topic=Tech&status=Live
```

Without filters, the endpoint returns both live and expired posts.

Expired posts remain readable, including their existing reactions and comments.

### Reaction example

Request:

```json
{
  "value": "like"
}
```

Response:

```json
{
  "post_id": 1,
  "likes": 2,
  "dislikes": 1
}
```

Each user can have one reaction per post. Repeating the same reaction does not increase the reaction count. Changing a reaction replaces the previous reaction.

Authors cannot react to their own posts.

Expired posts do not accept new or repeated reactions.

### Comment example

Request:

```json
{
  "body": "Containers improve application portability."
}
```

Users can add multiple comments to live posts, including their own posts.

Expired posts do not accept new comments.

### Most-active post

Example:

```http
GET /topics/Tech/most-active
```

The activity score is calculated using the total number of likes and dislikes.

Comments are excluded from the activity score.

Only live posts are considered. When activity scores are equal, the newest post is selected. If creation timestamps are also equal, the post with the lowest ID is selected.

The endpoint returns a list containing one post or an empty list when no live posts are available.

### HTTP error codes

| Code | Meaning |
|---|---|
| 401 | Missing, invalid or expired authentication, or incorrect login |
| 403 | Author attempts to react to their own post |
| 404 | Requested resource does not exist |
| 409 | Duplicate registration or interaction with an expired post |
| 422 | Invalid request data, topic, status or reaction |


## 9. Docker deployment

Build the Docker image:

```bash
docker build -t piazza-api:0.1.0 .
```

Run with persistent database storage:

```bash
docker run -d \
  --name piazza-api \
  -p 8000:8000 \
  --env-file .env \
  -v piazza-data:/app/data \
  piazza-api:0.1.0
```

Publish the image to Docker Hub:

```bash
docker login
docker tag piazza-api:0.1.0 <dockerhub-username>/piazza-api:0.1.0
docker push <dockerhub-username>/piazza-api:0.1.0
```

## 10. GCP virtual machine deployment

Create the `.env` file on the VM and configure a secure JWT secret. Allow inbound TCP traffic on port 8000 in the VM firewall.

Pull the published image:

```bash
docker pull <dockerhub-username>/piazza-api:0.1.0
```

Run the container:

```bash
docker run -d \
  --name piazza-api \
  --restart unless-stopped \
  -p 8000:8000 \
  --env-file .env \
  -v piazza-data:/app/data \
  <dockerhub-username>/piazza-api:0.1.0
```

Check the container and API:

```bash
docker ps
curl http://<VM-IP>:8000/health
```

## 11. Kubernetes deployment on GKE

The deployment will use:

- One replica
- A Deployment with the `Recreate` strategy
- A LoadBalancer Service
- A PersistentVolumeClaim for database storage
- A ConfigMap for non-sensitive configuration
- A Kubernetes Secret for sensitive configuration

Create a cluster:

```bash
gcloud container clusters create piazza-cluster --zone <zone>
```

Alternatively, connect to an existing cluster:

```bash
gcloud container clusters get-credentials piazza-cluster --zone <zone>
```

Create the JWT Secret:

```bash
kubectl create secret generic piazza-secret \
  --from-literal=JWT_SECRET_KEY='<secure-random-secret>'
```

Apply the Kubernetes configuration:

```bash
kubectl apply -f k8s/
```

Check the deployment:

```bash
kubectl get deployments
kubectl get pods
kubectl get services
kubectl get pvc
```

Find the external IP:

```bash
kubectl get service piazza-api
```

Access the API using the external IP and the port exposed by the Service.

### Update the application

Deploy a second image version:

```bash
kubectl set image deployment/piazza-api \
  piazza-api=<dockerhub-username>/piazza-api:0.2.0
```

Check the update:

```bash
kubectl rollout status deployment/piazza-api
```

## 12. Cleanup

After collecting deployment evidence, remove the Kubernetes resources and cluster:

```bash
kubectl delete -f k8s/
kubectl delete secret piazza-secret
gcloud container clusters delete piazza-cluster --zone <zone>
```

Check resource names and locations before deleting cloud resources.