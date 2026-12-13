# Piazza API

## 1. Project overview

Piazza is a discussion platform backend developed using Python and FastAPI. It provides a REST API for registered users to create posts, browse discussions, add comments and react to posts.

The application supports four topics: Politics, Health, Sport and Tech. Posts can be filtered by topic and status.

JWT authentication protects user operations. SQLite and SQLAlchemy provide persistent storage.

The application has passed 39 automated tests and has been deployed using Docker, Google Compute Engine and Google Kubernetes Engine (GKE).

Current version: 0.2.0

GitHub: https://github.com/BiniSol/piazza-cloud-api

Docker Hub: https://hub.docker.com/r/binisol/piazza-api/tags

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

- Python 3.14
- Git
- Docker
- Google Cloud SDK
- Kubernetes command-line tool

Docker and cloud tools are required for cloud deployment.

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
.\.venv\Scripts\Activate.ps1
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

Generate a JWT secret:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Replace the JWT secret placeholder with the generated value.

The access token expires after 30 minutes.

Do not commit `.env`, actual secrets or database files to GitHub.

## 6. Database

The application uses SQLite with SQLAlchemy to store users, posts, topics, reactions and comments.

The local database is stored at `./data/piazza.db`. Create the `data` directory if it does not exist.

For Docker and GKE deployments the database is stored at `/app/data/piazza.db`.

Database tables and predefined topics are initialised during application startup.

Persistent storage allows the database to remain available after container and Pod replacement.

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
python -m pytest tests/
```

Run tests with detailed output:

```bash
python -m pytest tests/ -v
```

Tests use isolated SQLite databases and a controllable clock for expiry testing.

Testing covers:

- Required TC01-TC20 integration scenarios
- User registration and authentication
- Request validation and error responses
- Post creation and topic filtering
- Post expiry
- Reaction transitions and repeated reactions
- Comments and expired post restrictions
- Most-active post ranking
- Database persistence

### Test results

| Result | Total |
|---|---:|
| Unit tests | 17 |
| API integration tests | 22 |
| Passed | 39 |
| Failed | 0 |
| Total | 39 |

All 39 tests passed with one dependency deprecation warning.

### Test documentation

- [Test matrix](test-matrix.md)
- [Test execution results](test-results.txt)

Save test results using Windows PowerShell:

```powershell
python -m pytest tests/ -v | Out-File -FilePath test-results.txt -Encoding utf8
```

## 8. API overview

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

### Login example

Request:

```json
{
  "email": "user@example.com",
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

The expiry timestamp must be in the future and include timezone information.

### Browse posts

Posts can be filtered by topic and status.

```http
GET /posts?topic=Tech&status=Live
```

Expired posts remain readable but do not accept reactions or comments.

### Reactions and comments

Each user can have one reaction per post. Repeating the same reaction does not increase the reaction count. Changing a reaction replaces the previous reaction.

Authors cannot react to their own posts.

Users can add multiple comments to live posts including their own posts.

### Most-active post

The activity score is calculated using the total number of likes and dislikes. Comments are excluded.

Only live posts are considered. Ties are resolved using the newest creation timestamp followed by the lowest post ID.

### HTTP error codes

| Code | Meaning |
|---|---|
| 401 | Missing, invalid or expired authentication |
| 403 | Author attempts to react to their own post |
| 404 | Requested resource does not exist |
| 409 | Duplicate registration or interaction with an expired post |
| 422 | Invalid request data |

## 9. Docker deployment

Published Docker images:

- `binisol/piazza-api:0.1.0`
- `binisol/piazza-api:0.2.0`

Build the Docker image:

```bash
docker build -t binisol/piazza-api:0.2.0 .
```

Configure the container environment file:

```env
DATABASE_URL=sqlite:////app/data/piazza.db
JWT_SECRET_KEY=replace-with-a-secure-secret
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Replace the JWT secret placeholder before running the container.

Run with persistent database storage:

```bash
docker run -d \
  --name piazza-api \
  --restart unless-stopped \
  -p 8000:8000 \
  --env-file .env \
  -v piazza-data:/app/data \
  binisol/piazza-api:0.2.0
```

Publish the image using an authorised Docker Hub account:

```bash
docker login -u binisol
docker push binisol/piazza-api:0.2.0
docker logout
```

Check the image digest:

```bash
docker image inspect binisol/piazza-api:0.2.0 \
  --format '{{index .RepoDigests 0}}'
```

## 10. GCP virtual machine deployment

The application was deployed using Google Compute Engine.

- Project: piazza-cloud-api
- Virtual machine: piazza-vm
- Zone: us-central1-c
- Operating system: Debian
- Application port: 8000
- Deployed image: binisol/piazza-api:0.1.0

Both Docker image versions were built on the virtual machine and published to Docker Hub.

Pull the initial image:

```bash
docker pull binisol/piazza-api:0.1.0
```

Run the container using the configuration in Section 9 with image version 0.1.0.

Docker commands may require `sudo` on the virtual machine.

Configure the firewall to allow inbound TCP traffic on port 8000 from an authorised IP address.

Check the container and API:

```bash
docker ps
curl http://localhost:8000/health
```

Application addresses:

- `http://<VM-IP>:8000/docs`
- `http://<VM-IP>:8000/health`

## 11. Kubernetes deployment on GKE

The deployment uses:

- Cluster: piazza-cluster
- Zone: us-central1-c
- One replica
- Recreate deployment strategy
- LoadBalancer Service: piazza-service
- PersistentVolumeClaim: piazza-pvc
- Storage: 1 GiB
- Access mode: ReadWriteOnce
- ConfigMap: piazza-config
- Secret: piazza-secret

Connect to the existing cluster:

```bash
gcloud container clusters get-credentials piazza-cluster \
  --zone us-central1-c \
  --project piazza-cloud-api
```

Create the JWT Secret once for a new deployment:

```bash
kubectl create secret generic piazza-secret \
  --from-literal=JWT_SECRET_KEY="$(openssl rand -hex 32)"
```

Update `loadBalancerSourceRanges` in `k8s/service.yaml` with the authorised client IP address.

Apply the Kubernetes configuration:

```bash
kubectl apply -f k8s/
```

Check the deployment:

```bash
kubectl rollout status deployment/piazza-api
kubectl get deployments
kubectl get pods
kubectl get services
kubectl get pvc
```

Find the external IP:

```bash
kubectl get service piazza-service
```

Application addresses:

- `http://<EXTERNAL-IP>/docs`
- `http://<EXTERNAL-IP>/health`

### Database persistence

Create a test post and record its ID.

Check the original Pod and persistent volume:

```bash
kubectl get pods -l app=piazza-api
kubectl get pvc piazza-pvc
```

Delete the application Pod:

```bash
kubectl delete pod -l app=piazza-api
```

Check the replacement Pod and persistent volume:

```bash
kubectl get pods -l app=piazza-api
kubectl get pvc piazza-pvc
```

Wait until the replacement Pod is ready before retrieving the original post.

The original post was successfully retrieved with HTTP 200 after Pod replacement.

### Update the application

The application was updated from version 0.1.0 to 0.2.0 by changing the image reference in `k8s/deployment.yaml`.

```yaml
image: binisol/piazza-api:0.2.0
```

Apply the updated configuration:

```bash
kubectl apply -f k8s/deployment.yaml
kubectl rollout status deployment/piazza-api
```

Check the deployed image and digest:

```bash
kubectl get pods -l app=piazza-api -o custom-columns='POD:.metadata.name,IMAGE:.spec.containers[0].image,DIGEST:.status.containerStatuses[0].imageID'
```

The original post with ID 1 was successfully retrieved with HTTP 200 after the application update.

The persistent volume and JWT Secret were retained during both tests.

The single replica and Recreate strategy reduce concurrent SQLite access but may cause brief service interruptions during updates.

## 12. Cleanup

After collecting deployment evidence and completing assessment access remove the Kubernetes resources:

```bash
kubectl delete -f k8s/
kubectl delete secret piazza-secret
```

Deleting the PersistentVolumeClaim may permanently remove the database.

Delete the cluster:

```bash
gcloud container clusters delete piazza-cluster \
  --zone us-central1-c \
  --project piazza-cloud-api
```

Stop the virtual machine:

```bash
gcloud compute instances stop piazza-vm \
  --zone us-central1-c \
  --project piazza-cloud-api
```

Check remaining disks, firewall rules and networking resources to avoid unnecessary charges.