# Piazza API

Project documentation for the Piazza discussion platform API.

## 1. Project overview

Piazza is a discussion platform backend developed using Python and FastAPI. It provides a REST API for registered users to create and browse discussion posts, organise discussions by topic, add comments and react to posts.

The application supports four topics: Politics, Health, Sport and Tech. Posts can be filtered by topic and status, and users can identify the most-active live discussions.

JWT bearer authentication will protect user operations, while SQLite and SQLAlchemy will provide persistent storage for user accounts, posts, reactions and comments.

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

Commit `.env.example` to GitHub, but keep `.env` and real secrets private.

## 6. Database

The application will use SQLite with SQLAlchemy to store users, posts, reactions and comments.

The database will be stored at `./data/piazza.db` locally and at `/app/data/piazza.db` in Docker and GKE, using persistent storage.

## 7. Running and testing

Start the local application:

```bash
python -m uvicorn main:app --reload --env-file .env
```

Local application addresses:

- API: `http://127.0.0.1:8000`
- API documentation: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

Run automated tests:

```bash
python -m pytest
```

Tests will use an isolated database and will not require cloud access.

## 8. API overview

The application will implement the following nine endpoints:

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

Protected endpoints will require a valid JWT bearer token:

```http
Authorization: Bearer <token>
```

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