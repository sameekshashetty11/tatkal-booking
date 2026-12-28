def test_user_registration_success(client):

    response = client.post(
        "/users/register",
        json={
            "full_name": "Test User",
            "email": "testuser@example.com",
            "phone_number": "9876543210",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["full_name"] == "Test User"
    assert data["email"] == "testuser@example.com"

    # Password must never be returned in the response
    assert "password" not in data
    assert "hashed_password" not in data

def test_duplicate_user_registration(client):

    user_data = {
        "full_name": "Test User",
        "email": "duplicate@example.com",
        "phone_number": "9876543210",
        "password": "TestPassword123"
    }

    # First registration
    first_response = client.post(
        "/users/register",
        json=user_data
    )

    assert first_response.status_code == 201

    # Attempt duplicate registration
    second_response = client.post(
        "/users/register",
        json=user_data
    )

    assert second_response.status_code == 409

    assert second_response.json()["detail"] == (
        "Email already registered"
    )
def test_user_login_success(client):

    # First register a user
    client.post(
        "/users/register",
        json={
            "full_name": "Login Test",
            "email": "logintest@example.com",
            "phone_number": "9876543210",
            "password": "TestPassword123"
        }
    )

    # Login with correct credentials
    response = client.post(
        "/users/login",
        json={
            "email": "logintest@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"

    # Verify the generated token
    profile_response = client.get(
        "/users/me",
        headers={
            "Authorization": f"Bearer {data['access_token']}"
        }
    )

    assert profile_response.status_code == 200
    assert profile_response.json()["email"] == "logintest@example.com"
def test_user_login_invalid_password(client):

    # Register a user
    client.post(
        "/users/register",
        json={
            "full_name": "Invalid Login Test",
            "email": "invalidlogin@example.com",
            "phone_number": "9876543210",
            "password": "CorrectPassword123"
        }
    )

    # Attempt login with an incorrect password
    response = client.post(
        "/users/login",
        json={
            "email": "invalidlogin@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Invalid email or password"
    )

    assert "access_token" not in response.json()
def test_get_profile_without_token(client):

    response = client.get("/users/me")

    assert response.status_code in (401, 403)
def test_get_profile_with_invalid_token(client):

    response = client.get(
        "/users/me",
        headers={
            "Authorization": "Bearer invalid.token.value"
        }
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Invalid or expired token"
    )