# Piazza API Test Matrix

## 1. Test Environment

- Testing framework: pytest
- API testing: FastAPI TestClient
- Database: Isolated temporary SQLite database
- Time control: Controllable clock fixture
- Test execution: `python -m pytest`
- Test evidence: `test-results.txt`

## 2. Required Integration Scenarios

All TC01–TC20 scenarios are implemented in
`tests/test_api.py::test_piazza_workflow`.

| ID | Test scenario | Expected result | Result |
|---|---|---|---|
| TC01 | Register Olga, Nick, Mary and Nestor | 201 | Pass |
| TC02 | Login and obtain JWT tokens | 200 | Pass |
| TC03 | Access posts without authentication | 401 | Pass |
| TC04 | Olga creates a Tech post | 201 | Pass |
| TC05 | Nick creates a Tech post | 201 | Pass |
| TC06 | Mary creates a Tech post | 201 | Pass |
| TC07 | Browse Tech posts | Three posts | Pass |
| TC08 | Nick and Olga like Mary's post | 200 | Pass |
| TC09 | Nestor reacts to Nick's and Mary's posts | 200 | Pass |
| TC10 | Verify reaction counts | Correct counts | Pass |
| TC11 | Mary reacts to her own post | 403 | Pass |
| TC12 | Nick and Olga add multiple comments | 201 | Pass |
| TC13 | Verify reactions and comments | Correct data | Pass |
| TC14 | Nestor creates a Health post | 201 | Pass |
| TC15 | Browse Health posts | Matching post | Pass |
| TC16 | Mary comments on Health post | 201 | Pass |
| TC17 | React to expired Health post | 409 | Pass |
| TC18 | Retrieve expired Health post | 200 | Pass |
| TC19 | Browse expired Sport posts | Empty list | Pass |
| TC20 | Retrieve most-active Tech post | Mary's post | Pass |

## 3. Business Rule Tests

File: `tests/test_unit.py`

| Test function | Result |
|---|---|
| test_controllable_clock | Pass |
| test_expiry_before_boundary | Pass |
| test_expiry_at_boundary | Pass |
| test_expiry_after_boundary | Pass |
| test_first_like | Pass |
| test_first_dislike | Pass |
| test_repeated_like | Pass |
| test_repeated_dislike | Pass |
| test_like_to_dislike | Pass |
| test_dislike_to_like | Pass |
| test_ranking_no_live_posts | Pass |
| test_ranking_zero_reactions | Pass |
| test_ranking_highest_score | Pass |
| test_ranking_newest_post | Pass |
| test_ranking_lowest_id | Pass |
| test_ranking_excludes_expired | Pass |

## 4. Additional API Tests

File: `tests/test_api.py`

| Test function | Expected result | Result |
|---|---|---|
| test_duplicate_registration | 409 | Pass |
| test_incorrect_login | 401 | Pass |
| test_invalid_token | 401 | Pass |
| test_expired_token | 401 | Pass |
| test_invalid_post_input | 422 (8 cases) | Pass |
| test_invalid_topic | 422 | Pass |
| test_invalid_status | 422 | Pass |
| test_missing_post | 404 | Pass |
| test_invalid_reaction | 422 | Pass |
| test_empty_comment | 422 (2 cases) | Pass |
| test_multiple_topics | Correct topic filtering | Pass |
| test_author_can_comment | 201 | Pass |
| test_api_reaction_transitions | Correct reaction counts | Pass |

## 5. Database Persistence

File: `tests/test_unit.py`

| Test function | Expected result | Result |
|---|---|---|
| test_database_persistence | Data retained after reopening SQLite | Pass |

## 6. Test Results Summary

| Category | Tests passed |
|---|---:|
| Business rule tests | 16 |
| TC01-TC20 integration workflow | 1 |
| Additional authentication tests | 4 |
| Input validation tests | 11 |
| Additional API tests | 6 |
| Database persistence | 1 |
| Total | 39 |

- Passed: 39
- Failed: 0
- Pass rate: 100%

TC01-TC20 are executed as a single integration workflow.
Parametrised tests are counted individually by pytest.

The tests use isolated SQLite databases and do not require
cloud credentials or a deployed application.