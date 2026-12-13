# Development Log

## Milestone 1 – Initial Project Setup (12 to 19 November 2026)

### 1. Work completed

- Created the Piazza API project directory.
- Created and activated a Python virtual environment.
- Installed the initial project dependencies.
- Created the initial FastAPI application.
- Added a health-check endpoint.
- Created the project README documentation.
- Added a `.gitignore` file to exclude virtual environments, local databases and sensitive configuration.
- Created `.env.example` for application configuration.
- Initialised the local Git repository.

### 2. Key decisions

- Configuration, including the database location, JWT secret and token expiry, will be read from environment variables. This allows the same application code to run locally, on a GCP virtual machine and on GKE without requiring environment-specific code changes.
- Sensitive configuration will be kept outside the application source code to prevent credentials from being committed to GitHub.
- SQLite will be used as the initial database, with persistent storage planned for Docker and GKE deployments.

### 3. Related project and commits

- **GitHub repository:** https://github.com/BiniSol/piazza-cloud-api
- **Milestone 1 commit:** [Initial project setup and documentation](https://github.com/BiniSol/piazza-cloud-api/commit/e06f84266a97b3e00268f78a29a39b2847141682)
- **Full commit SHA:** `e06f84266a97b3e00268f78a29a39b2847141682`
- **Commit history:** https://github.com/BiniSol/piazza-cloud-api/commits/

### 4. Technical references and documentation

- Cloud Computing teaching repository (`warestack/cc`) – module approach, recommended technologies and practical implementation guidance.
- [FastAPI – Official Tutorial](https://fastapi.tiangolo.com/tutorial/) – application setup and API development.
- [FastAPI – SQL Databases](https://fastapi.tiangolo.com/tutorial/sql-databases/) – database integration concepts.
- [FastAPI – Settings and Environment Variables](https://fastapi.tiangolo.com/advanced/settings/) – application configuration and environment variables.
- [Python – Virtual Environments](https://docs.python.org/3/library/venv.html) – creating and managing the project environment.
- [GitHub Docs – About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes) – repository documentation.
- [GitHub Docs – Ignoring Files](https://docs.github.com/en/get-started/git-basics/ignoring-files) – excluding files from Git.

### 5. Current project status

- Initial FastAPI application created.
- Health-check endpoint available.
- Python virtual environment configured.
- Initial dependencies installed.
- Project documentation and configuration files created.
- Core API functionality, database integration and automated tests remain to be implemented.

### 6. Next steps

- Implement database configuration using SQLAlchemy.
- Develop user registration and authentication.
- Implement JWT-based authentication.
- Develop Piazza post creation and browsing functionality.
- Implement reactions and comments.
- Add automated tests using Pytest.
- Prepare Docker and Google Cloud deployment configurations.

## Milestone 2 – Database Configuration (7 December 2026)

### 1. Work completed

- Added python-dotenv to the project dependencies.
- Created a private .env file for configuration.
- Set up the SQLite database location.
- Created a folder to store the database.
- Configured the database engine and sessions using SQLAlchemy.
- Created the base class for database models.
- Tested the database connection successfully.
- Confirmed that the piazza.db file was created.
- Checked that private settings and database files are excluded from Git.

### 2. Key decisions

- Used SQLite for local database storage.
- Used SQLAlchemy to manage database connections and sessions.
- Used environment variables to manage application settings.
- Kept private settings and database files outside the Git repository.
- Separated database configuration from database models to keep the code organised.
- Chose a configurable database location to support future Docker and Kubernetes deployment.



## Milestone 3 - Database Models (9 December 2026)

### 1. Work completed

- Implemented User, Post, Topic, Reaction and Comment models in `models.py`.
- Created the `post_topics` association table.
- Configured relationships between database models.
- Created all six SQLite database tables.
- Verified table names and column definitions.

### 2. Key decisions

- Used a many-to-many relationship between posts and topics.
- Applied unique constraints to prevent duplicate emails and reactions.
- Used foreign keys to connect database tables.
- Restricted reaction values to `like` and `dislike`.
- Designed the User model to store hashed passwords.

## Milestone 4 - User Registration and Authentication (10 December 2026)

### 1. Work completed

- Installed authentication dependencies and updated `requirements.txt`.
- Created `security.py` for password hashing and JWT management.
- Created `schemas.py` for request and response validation.
- Configured database session management.
- Implemented user registration and login endpoints.
- Implemented JWT bearer-token authentication.
- Manually tested registration, login and token authentication using Swagger UI.
- Verified rejection of duplicate registrations, incorrect passwords, and missing, invalid and expired tokens.

### 2. Key decisions

- Used Argon2 for secure password hashing.
- Used HS256 for JWT signing and verification.
- Stored JWT configuration in environment variables.
- Used separate request and response schemas to prevent password exposure.
- Implemented reusable authentication and database session dependencies.
## Milestone 5 - Post Creation and Browsing (10 December 2026)

### 1. Work completed

- Configured the four compulsory topics: Politics, Health, Sport and Tech.
- Created post request and response schemas in `schemas.py`.
- Implemented post creation, browsing and individual post retrieval endpoints.
- Implemented filtering by topic and post status.
- Implemented title, body, topic and expiry timestamp validation.
- Applied JWT authentication to post endpoints.
- Manually tested post creation, browsing, filtering, retrieval and selected validation scenarios using Swagger UI.

### 2. Key decisions

- Used UTC timestamps for consistent expiry calculations.
- Generated post IDs and creation timestamps on the server.
- Calculated post status dynamically based on expiry time.
- Supported multiple topics per post.
- Implemented reusable functions for post status and response construction.
- Deferred comprehensive automated testing to the pytest stage.

## Milestone 6 - Post Reactions and Comments (10 December 2026)

### 1. Work completed

- Created request and response schemas for post reactions.
- Implemented the reaction endpoint.
- Implemented reaction creation, repetition and switching logic.
- Implemented restrictions on self-reactions and expired posts.
- Created the comment request schema with input validation.
- Implemented the comment creation endpoint.
- Applied JWT authentication to both endpoints.
- Verified database models, schemas and endpoint imports.

### 2. Key decisions

- Enforced one reaction per user per post.
- Updated existing reactions instead of creating duplicates.
- Allowed multiple comments by the same user.
- Allowed authors to comment on their own posts.
- Prevented interactions with expired posts.
- Deferred functional testing to the automated pytest stage.

## Milestone 7 - Most-Active Post Ranking (10 December 2026)

### 1. Work completed

- Implemented the most-active post endpoint.
- Reused existing topic filtering and post status functions.
- Implemented ranking based on total likes and dislikes.
- Implemented timestamp and post ID tie-breaking rules.
- Excluded expired posts from ranking.
- Returned an empty list when no live posts are available.
- Applied JWT authentication.
- Successfully verified the endpoint import.

### 2. Key decisions

- Reused existing browsing logic to avoid code duplication.
- Excluded comments from the activity score.
- Prioritised newer posts when activity scores are equal.
- Used the lowest post ID when timestamps are equal.


## Milestone 8 - Testing and Verification (11 December 2026)

### 1. Work completed

- Configured pytest and FastAPI TestClient.
- Implemented isolated SQLite test databases.
- Configured a controllable clock for expiry testing.
- Completed all required TC01-TC20 integration scenarios.
- Tested registration, login and JWT authentication.
- Tested input validation and error responses.
- Verified reaction transitions and repeated reactions.
- Tested post expiry boundaries.
- Verified most-active post ranking and tie-breaking rules.
- Tested multiple-topic posts and comments.
- Verified database persistence after closing and reopening SQLite.
- Resolved missing topic records in the test database.
- Successfully executed 39 tests with no failures.
- Created test-matrix.md to document test coverage.
- Saved pytest execution output in test-results.txt.

### 2. Key decisions

- Used temporary SQLite databases to protect development data.
- Used pytest fixtures to maintain test isolation.
- Used a controllable clock instead of waiting for posts to expire.
- Grouped TC01-TC20 into a single integration workflow.
- Tested business rules directly alongside API integration tests.
- Verified database persistence using the same temporary database file.
- Ensured tests can run without cloud credentials or deployed services.

### Database Initialization and Deployment Fix (12 December 2026)

- Identified missing database tables during Docker deployment.
- Implemented database initialization using FastAPI lifespan.
- Added default topic initialization with duplicate prevention.
- Added database engine disposal during application shutdown.
- Successfully reran all 39 automated tests.
- Verified application startup using a separate SQLite database.

## Milestone 9 - Docker and GCP Virtual Machine Deployment (11 to 13 December 2026)

### 1. Work completed

- Created Dockerfile and .dockerignore.
- Created a GCP virtual machine and installed Docker.
- Resolved database initialisation issues.
- Built and deployed Docker image version 0.1.0.
- Configured persistent storage and firewall access.
- Verified application functionality.
- Published the image to Docker Hub.

### 2. Key decisions

- Used the GCP virtual machine due to local Docker configuration issues.
- Used a Docker named volume for database persistence.

### 3. Related commits

- [Add Docker container configuration](https://github.com/BiniSol/piazza-cloud-api/commit/796435f)
- [Fix database initialization and connection cleanup](https://github.com/BiniSol/piazza-cloud-api/commit/3073cd3)

## Milestone 10 - Kubernetes Deployment (13 December 2026)

### 1. Work completed

- Created and configured the GKE cluster.
- Created Deployment, Service, ConfigMap and PersistentVolumeClaim files.
- Configured the JWT Secret.
- Deployed application version 0.1.0.
- Verified external API access.
- Tested database persistence after Pod replacement.

### 2. Key decisions

- Used a single replica and Recreate strategy for SQLite.
- Used a 1 GiB persistent volume.
- Restricted external access to an authorised IP address.

### 3. Related commits

- [Add Kubernetes deployment and persistent storage configuration](https://github.com/BiniSol/piazza-cloud-api/commit/b873c16)
- [Restrict Kubernetes LoadBalancer access](https://github.com/BiniSol/piazza-cloud-api/commit/42f2ab5)

## Milestone 11 - Application Update and Final Verification (13 December 2026)

### 1. Work completed

- Updated the application to version 0.2.0.
- Successfully reran all 39 automated tests.
- Built and published the updated Docker image.
- Updated the Kubernetes deployment.
- Verified database persistence after the update.
- Collected deployment evidence.
- Updated project documentation.

### 2. Related commits

- [Update Piazza API to version 0.2.0](https://github.com/BiniSol/piazza-cloud-api/commit/65ca3)
- [Update Kubernetes deployment to version 0.2.0](https://github.com/BiniSol/piazza-cloud-api/commit/cdf2712)

## Technical references

- https://docs.docker.com/
- https://cloud.google.com/compute/docs
- https://cloud.google.com/kubernetes-engine/docs
- https://kubernetes.io/docs/

## Final project status

- All required API endpoints implemented.
- All 39 automated tests passed.
- Docker and GKE deployments completed.
- Database persistence verified.
- Project documentation completed.
- Report and cloud resource cleanup outstanding.
