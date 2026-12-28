def test_create_booking_without_token(client):
    response = client.post(
        "/bookings/",
        json={
            "schedule_id": 1,
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Test Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": 1
                }
            ]
        }
    )

    assert response.status_code in [401, 403]
def test_create_booking_with_invalid_token(client):
    response = client.post(
        "/bookings/",
        headers={
            "Authorization": "Bearer invalid.token.value"
        },
        json={
            "schedule_id": 1,
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Test Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": 1
                }
            ]
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"
def test_create_booking_with_nonexistent_schedule(client):
    # Register a user
    client.post(
        "/users/register",
        json={
            "full_name": "Booking Tester",
            "email": "bookingtest@example.com",
            "password": "TestPass123",
            "phone_number": "9876543210"
        }
    )

    # Login and obtain JWT token
    login_response = client.post(
        "/users/login",
        json={
            "email": "bookingtest@example.com",
            "password": "TestPass123"
        }
    )

    token = login_response.json()["access_token"]

    # Attempt booking with a schedule that does not exist
    response = client.post(
        "/bookings/",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "schedule_id": 99999,
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Test Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": 1
                }
            ]
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Train schedule not found"
def test_create_booking_success(client):
    from datetime import timedelta
    from app.core.date_utils import india_today

    # 1. Register a user
    client.post(
        "/users/register",
        json={
            "full_name": "Booking Tester",
            "email": "successbooking@example.com",
            "password": "TestPass123",
            "phone_number": "9876543210"
        }
    )

    # 2. Login
    login = client.post(
        "/users/login",
        json={
            "email": "successbooking@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Create source and destination stations
    source = client.post(
        "/stations/",
        json={
            "station_code": "HYDT",
            "station_name": "Hyderabad Test",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    ).json()

    destination = client.post(
        "/stations/",
        json={
            "station_code": "SCT",
            "station_name": "Secunderabad Test",
            "city": "Secunderabad",
            "state": "Telangana"
        }
    ).json()

    # 4. Create a train
    train = client.post(
        "/trains/",
        json={
            "train_number": "AT900031",
            "train_name": "Booking Test Express",
            "source_station_id": source["id"],
            "destination_station_id": destination["id"],
            "departure_time": "08:00:00",
            "arrival_time": "10:00:00",
            "total_seats": 10
        }
    ).json()

    # 5. Create a future schedule with 5 Tatkal seats
    schedule = client.post(
        "/schedules/",
        json={
            "train_id": train["id"],
            "journey_date": (
                india_today() + timedelta(days=30)
            ).isoformat(),
            "tatkal_seat_count": 5
        }
    ).json()

    # 6. Get an available Tatkal seat
    seats_response = client.get(
        f"/schedules/{schedule['id']}/seats"
    )

    tatkal_seat = next(
        seat for seat in seats_response.json()
        if seat["quota_type"] == "TATKAL"
    )

    # 7. Book the seat
    response = client.post(
        "/bookings/",
        headers=headers,
        json={
            "schedule_id": schedule["id"],
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Test Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": tatkal_seat["id"]
                }
            ]
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["status"] == "CONFIRMED"
    assert data["schedule_id"] == schedule["id"]
    assert len(data["passengers"]) == 1
    assert data["passengers"][0]["passenger_name"] == "Test Passenger"

    # 8. Verify that the seat is now booked
    updated_seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    booked_seat = next(
        seat for seat in updated_seats
        if seat["id"] == tatkal_seat["id"]
    )

    assert booked_seat["status"] == "BOOKED"
def test_booking_already_booked_seat_returns_conflict(client):
    from datetime import timedelta
    from app.core.date_utils import india_today

    # Register and login a user
    client.post(
        "/users/register",
        json={
            "full_name": "Duplicate Tester",
            "email": "duplicatebooking@example.com",
            "password": "TestPass123"
        }
    )

    login = client.post(
        "/users/login",
        json={
            "email": "duplicatebooking@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create stations
    source = client.post(
        "/stations/",
        json={
            "station_code": "HYDT",
            "station_name": "Hyderabad Test",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    ).json()

    destination = client.post(
        "/stations/",
        json={
            "station_code": "SCT",
            "station_name": "Secunderabad Test",
            "city": "Secunderabad",
            "state": "Telangana"
        }
    ).json()

    # Create train
    train = client.post(
        "/trains/",
        json={
            "train_number": "AT900032",
            "train_name": "Duplicate Test Express",
            "source_station_id": source["id"],
            "destination_station_id": destination["id"],
            "departure_time": "08:00:00",
            "arrival_time": "10:00:00",
            "total_seats": 10
        }
    ).json()

    # Create schedule
    schedule = client.post(
        "/schedules/",
        json={
            "train_id": train["id"],
            "journey_date": (
                india_today() + timedelta(days=30)
            ).isoformat(),
            "tatkal_seat_count": 5
        }
    ).json()

    # Select one Tatkal seat
    seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    tatkal_seat = next(
        seat for seat in seats
        if seat["quota_type"] == "TATKAL"
    )

    booking_data = {
        "schedule_id": schedule["id"],
        "quota_type": "TATKAL",
        "passengers": [
            {
                "passenger_name": "Test Passenger",
                "age": 22,
                "gender": "FEMALE",
                "seat_id": tatkal_seat["id"]
            }
        ]
    }

    # First booking should succeed
    first_response = client.post(
        "/bookings/",
        headers=headers,
        json=booking_data
    )

    assert first_response.status_code == 201

    # Second booking of the same seat should fail
    second_response = client.post(
        "/bookings/",
        headers=headers,
        json=booking_data
    )

    assert second_response.status_code == 409
    assert "no longer available" in second_response.json()["detail"]
def test_booking_same_seat_twice_in_one_request(client):
    # Register user
    client.post(
        "/users/register",
        json={
            "full_name": "Duplicate Seat Tester",
            "email": "duplicateseat@example.com",
            "password": "TestPass123"
        }
    )

    # Login
    login = client.post(
        "/users/login",
        json={
            "email": "duplicateseat@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]

    # Submit the same seat twice
    response = client.post(
        "/bookings/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "schedule_id": 1,
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Passenger One",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": 1
                },
                {
                    "passenger_name": "Passenger Two",
                    "age": 24,
                    "gender": "MALE",
                    "seat_id": 1
                }
            ]
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "A seat cannot be selected more than once"
    )
def test_booking_with_wrong_quota_returns_error(client):
    from datetime import timedelta
    from app.core.date_utils import india_today

    # Register and login
    client.post(
        "/users/register",
        json={
            "full_name": "Quota Tester",
            "email": "quotatester@example.com",
            "password": "TestPass123"
        }
    )

    login = client.post(
        "/users/login",
        json={
            "email": "quotatester@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create stations
    source = client.post(
        "/stations/",
        json={
            "station_code": "HYDT",
            "station_name": "Hyderabad Test",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    ).json()

    destination = client.post(
        "/stations/",
        json={
            "station_code": "SCT",
            "station_name": "Secunderabad Test",
            "city": "Secunderabad",
            "state": "Telangana"
        }
    ).json()

    # Create train
    train = client.post(
        "/trains/",
        json={
            "train_number": "AT900033",
            "train_name": "Quota Test Express",
            "source_station_id": source["id"],
            "destination_station_id": destination["id"],
            "departure_time": "08:00:00",
            "arrival_time": "10:00:00",
            "total_seats": 10
        }
    ).json()

    # Create schedule with 5 Tatkal seats
    schedule = client.post(
        "/schedules/",
        json={
            "train_id": train["id"],
            "journey_date": (
                india_today() + timedelta(days=30)
            ).isoformat(),
            "tatkal_seat_count": 5
        }
    ).json()

    seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    tatkal_seat = next(
        seat for seat in seats
        if seat["quota_type"] == "TATKAL"
    )

    # Attempt to book a Tatkal seat using General quota
    response = client.post(
        "/bookings/",
        headers=headers,
        json={
            "schedule_id": schedule["id"],
            "quota_type": "GENERAL",
            "passengers": [
                {
                    "passenger_name": "Quota Test Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": tatkal_seat["id"]
                }
            ]
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "One or more selected seats do not belong to the selected quota"
    )
def test_booking_multiple_passengers_success(client):
    from datetime import timedelta
    from app.core.date_utils import india_today

    # Register and login
    client.post(
        "/users/register",
        json={
            "full_name": "Multiple Passenger Tester",
            "email": "multipassenger@example.com",
            "password": "TestPass123"
        }
    )

    login = client.post(
        "/users/login",
        json={
            "email": "multipassenger@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create stations
    source = client.post(
        "/stations/",
        json={
            "station_code": "HYDT",
            "station_name": "Hyderabad Test",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    ).json()

    destination = client.post(
        "/stations/",
        json={
            "station_code": "SCT",
            "station_name": "Secunderabad Test",
            "city": "Secunderabad",
            "state": "Telangana"
        }
    ).json()

    # Create train
    train = client.post(
        "/trains/",
        json={
            "train_number": "AT900034",
            "train_name": "Multiple Passenger Express",
            "source_station_id": source["id"],
            "destination_station_id": destination["id"],
            "departure_time": "08:00:00",
            "arrival_time": "10:00:00",
            "total_seats": 10
        }
    ).json()

    # Create schedule with 5 Tatkal seats
    schedule = client.post(
        "/schedules/",
        json={
            "train_id": train["id"],
            "journey_date": (
                india_today() + timedelta(days=30)
            ).isoformat(),
            "tatkal_seat_count": 5
        }
    ).json()

    # Get two available Tatkal seats
    seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    tatkal_seats = [
        seat for seat in seats
        if seat["quota_type"] == "TATKAL"
    ][:2]

    assert len(tatkal_seats) == 2

    # Book both passengers together
    response = client.post(
        "/bookings/",
        headers=headers,
        json={
            "schedule_id": schedule["id"],
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Passenger One",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": tatkal_seats[0]["id"]
                },
                {
                    "passenger_name": "Passenger Two",
                    "age": 24,
                    "gender": "MALE",
                    "seat_id": tatkal_seats[1]["id"]
                }
            ]
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["status"] == "CONFIRMED"
    assert len(data["passengers"]) == 2

    # Verify both seats are booked
    updated_seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    booked_seat_ids = [
        seat["id"] for seat in updated_seats
        if seat["status"] == "BOOKED"
    ]

    assert tatkal_seats[0]["id"] in booked_seat_ids
    assert tatkal_seats[1]["id"] in booked_seat_ids
def test_get_my_bookings(client):
    from datetime import timedelta
    from app.core.date_utils import india_today

    # 1. Register and login
    client.post(
        "/users/register",
        json={
            "full_name": "History Tester",
            "email": "historytest@example.com",
            "password": "TestPass123"
        }
    )

    login = client.post(
        "/users/login",
        json={
            "email": "historytest@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create stations
    source = client.post(
        "/stations/",
        json={
            "station_code": "HYDT",
            "station_name": "Hyderabad Test",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    ).json()

    destination = client.post(
        "/stations/",
        json={
            "station_code": "SCT",
            "station_name": "Secunderabad Test",
            "city": "Secunderabad",
            "state": "Telangana"
        }
    ).json()

    # 3. Create train
    train = client.post(
        "/trains/",
        json={
            "train_number": "AT900035",
            "train_name": "History Test Express",
            "source_station_id": source["id"],
            "destination_station_id": destination["id"],
            "departure_time": "08:00:00",
            "arrival_time": "10:00:00",
            "total_seats": 10
        }
    ).json()

    # 4. Create schedule
    schedule = client.post(
        "/schedules/",
        json={
            "train_id": train["id"],
            "journey_date": (
                india_today() + timedelta(days=30)
            ).isoformat(),
            "tatkal_seat_count": 5
        }
    ).json()

    # 5. Get an available Tatkal seat
    seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    tatkal_seat = next(
        seat for seat in seats
        if seat["quota_type"] == "TATKAL"
    )

    # 6. Create a booking
    booking_response = client.post(
        "/bookings/",
        headers=headers,
        json={
            "schedule_id": schedule["id"],
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "History Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": tatkal_seat["id"]
                }
            ]
        }
    )

    assert booking_response.status_code == 201

    # 7. Fetch booking history
    response = client.get(
        "/bookings/my-bookings",
        headers=headers
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["status"] == "CONFIRMED"
    assert data[0]["schedule_id"] == schedule["id"]
    assert data[0]["passengers"][0]["passenger_name"] == (
        "History Passenger"
    )
def test_get_booking_by_reference(client):
    from datetime import timedelta
    from app.core.date_utils import india_today

    # Register and login
    client.post(
        "/users/register",
        json={
            "full_name": "Reference Tester",
            "email": "referencetest@example.com",
            "password": "TestPass123"
        }
    )

    login = client.post(
        "/users/login",
        json={
            "email": "referencetest@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create stations
    source = client.post(
        "/stations/",
        json={
            "station_code": "HYDT",
            "station_name": "Hyderabad Test",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    ).json()

    destination = client.post(
        "/stations/",
        json={
            "station_code": "SCT",
            "station_name": "Secunderabad Test",
            "city": "Secunderabad",
            "state": "Telangana"
        }
    ).json()

    # Create train
    train = client.post(
        "/trains/",
        json={
            "train_number": "AT900036",
            "train_name": "Reference Test Express",
            "source_station_id": source["id"],
            "destination_station_id": destination["id"],
            "departure_time": "08:00:00",
            "arrival_time": "10:00:00",
            "total_seats": 10
        }
    ).json()

    # Create schedule
    schedule = client.post(
        "/schedules/",
        json={
            "train_id": train["id"],
            "journey_date": (
                india_today() + timedelta(days=30)
            ).isoformat(),
            "tatkal_seat_count": 5
        }
    ).json()

    # Get an available Tatkal seat
    seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    tatkal_seat = next(
        seat for seat in seats
        if seat["quota_type"] == "TATKAL"
    )

    # Create booking
    booking_response = client.post(
        "/bookings/",
        headers=headers,
        json={
            "schedule_id": schedule["id"],
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Reference Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": tatkal_seat["id"]
                }
            ]
        }
    )

    assert booking_response.status_code == 201

    booking_reference = booking_response.json()["booking_reference"]

    # Retrieve booking using its reference
    response = client.get(
        f"/bookings/{booking_reference}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["booking_reference"] == booking_reference
    assert response.json()["status"] == "CONFIRMED"
    assert response.json()["passengers"][0]["passenger_name"] == (
        "Reference Passenger"
    )
def test_get_nonexistent_booking_reference(client):
    # Register user
    client.post(
        "/users/register",
        json={
            "full_name": "Missing Booking Tester",
            "email": "missingbooking@example.com",
            "password": "TestPass123"
        }
    )

    # Login
    login = client.post(
        "/users/login",
        json={
            "email": "missingbooking@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]

    # Request a booking reference that does not exist
    response = client.get(
        "/bookings/TKTNONEXISTENT",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Booking not found"
def test_cancel_booking_success(client):
    from datetime import timedelta
    from app.core.date_utils import india_today

    # 1. Register and login
    client.post(
        "/users/register",
        json={
            "full_name": "Cancellation Tester",
            "email": "cancellationtest@example.com",
            "password": "TestPass123"
        }
    )

    login = client.post(
        "/users/login",
        json={
            "email": "cancellationtest@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create stations
    source = client.post(
        "/stations/",
        json={
            "station_code": "HYDT",
            "station_name": "Hyderabad Test",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    ).json()

    destination = client.post(
        "/stations/",
        json={
            "station_code": "SCT",
            "station_name": "Secunderabad Test",
            "city": "Secunderabad",
            "state": "Telangana"
        }
    ).json()

    # 3. Create train
    train = client.post(
        "/trains/",
        json={
            "train_number": "AT900037",
            "train_name": "Cancellation Test Express",
            "source_station_id": source["id"],
            "destination_station_id": destination["id"],
            "departure_time": "08:00:00",
            "arrival_time": "10:00:00",
            "total_seats": 10
        }
    ).json()

    # 4. Create future schedule
    schedule = client.post(
        "/schedules/",
        json={
            "train_id": train["id"],
            "journey_date": (
                india_today() + timedelta(days=30)
            ).isoformat(),
            "tatkal_seat_count": 5
        }
    ).json()

    # 5. Select an available Tatkal seat
    seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    tatkal_seat = next(
        seat for seat in seats
        if seat["quota_type"] == "TATKAL"
    )

    # 6. Create booking
    booking = client.post(
        "/bookings/",
        headers=headers,
        json={
            "schedule_id": schedule["id"],
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Cancellation Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": tatkal_seat["id"]
                }
            ]
        }
    )

    assert booking.status_code == 201

    booking_reference = booking.json()["booking_reference"]

    # 7. Cancel booking
    cancellation = client.post(
        f"/bookings/{booking_reference}/cancel",
        headers=headers
    )

    assert cancellation.status_code == 200
    assert cancellation.json()["status"] == "CANCELLED"

    # 8. Verify that the seat is available again
    updated_seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    released_seat = next(
        seat for seat in updated_seats
        if seat["id"] == tatkal_seat["id"]
    )

    assert released_seat["status"] == "AVAILABLE"
def test_cancel_booking_without_token(client):
    response = client.post(
        "/bookings/TKTNONEXISTENT/cancel"
    )

    assert response.status_code in [401, 403]
def test_cancel_booking_twice_returns_conflict(client):
    from datetime import timedelta
    from app.core.date_utils import india_today

    # 1. Register and login
    client.post(
        "/users/register",
        json={
            "full_name": "Double Cancel Tester",
            "email": "doublecancel@example.com",
            "password": "TestPass123"
        }
    )

    login = client.post(
        "/users/login",
        json={
            "email": "doublecancel@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create stations
    source = client.post(
        "/stations/",
        json={
            "station_code": "HYDT",
            "station_name": "Hyderabad Test",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    ).json()

    destination = client.post(
        "/stations/",
        json={
            "station_code": "SCT",
            "station_name": "Secunderabad Test",
            "city": "Secunderabad",
            "state": "Telangana"
        }
    ).json()

    # 3. Create train
    train = client.post(
        "/trains/",
        json={
            "train_number": "AT900038",
            "train_name": "Double Cancel Express",
            "source_station_id": source["id"],
            "destination_station_id": destination["id"],
            "departure_time": "08:00:00",
            "arrival_time": "10:00:00",
            "total_seats": 10
        }
    ).json()

    # 4. Create schedule
    schedule = client.post(
        "/schedules/",
        json={
            "train_id": train["id"],
            "journey_date": (
                india_today() + timedelta(days=30)
            ).isoformat(),
            "tatkal_seat_count": 5
        }
    ).json()

    # 5. Select a Tatkal seat
    seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    tatkal_seat = next(
        seat for seat in seats
        if seat["quota_type"] == "TATKAL"
    )

    # 6. Create booking
    booking = client.post(
        "/bookings/",
        headers=headers,
        json={
            "schedule_id": schedule["id"],
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Double Cancel Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": tatkal_seat["id"]
                }
            ]
        }
    )

    assert booking.status_code == 201

    reference = booking.json()["booking_reference"]

    # 7. Cancel once successfully
    first_cancel = client.post(
        f"/bookings/{reference}/cancel",
        headers=headers
    )

    assert first_cancel.status_code == 200
    assert first_cancel.json()["status"] == "CANCELLED"

    # 8. Attempt cancellation again
    second_cancel = client.post(
        f"/bookings/{reference}/cancel",
        headers=headers
    )

    assert second_cancel.status_code == 409
    assert second_cancel.json()["detail"] == "Booking is already cancelled"
def test_cancel_nonexistent_booking(client):
    # Register user
    client.post(
        "/users/register",
        json={
            "full_name": "Missing Cancel Tester",
            "email": "missingcancel@example.com",
            "password": "TestPass123"
        }
    )

    # Login
    login = client.post(
        "/users/login",
        json={
            "email": "missingcancel@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]

    # Attempt to cancel a booking that does not exist
    response = client.post(
        "/bookings/TKTNOTFOUND/cancel",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Booking not found"
def test_user_cannot_access_another_users_booking(client):
    from datetime import timedelta
    from app.core.date_utils import india_today

    # Register two users
    for name, email in [
        ("Booking Owner", "owner@example.com"),
        ("Other User", "other@example.com")
    ]:
        response = client.post(
            "/users/register",
            json={
                "full_name": name,
                "email": email,
                "password": "TestPass123"
            }
        )
        assert response.status_code == 201

    # Login both users
    owner_login = client.post(
        "/users/login",
        json={
            "email": "owner@example.com",
            "password": "TestPass123"
        }
    )

    other_login = client.post(
        "/users/login",
        json={
            "email": "other@example.com",
            "password": "TestPass123"
        }
    )

    owner_headers = {
        "Authorization": f"Bearer {owner_login.json()['access_token']}"
    }

    other_headers = {
        "Authorization": f"Bearer {other_login.json()['access_token']}"
    }

    # Create stations
    source = client.post(
        "/stations/",
        json={
            "station_code": "HYDT",
            "station_name": "Hyderabad Test",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    ).json()

    destination = client.post(
        "/stations/",
        json={
            "station_code": "SCT",
            "station_name": "Secunderabad Test",
            "city": "Secunderabad",
            "state": "Telangana"
        }
    ).json()

    # Create train
    train = client.post(
        "/trains/",
        json={
            "train_number": "AT900041",
            "train_name": "Security Test Express",
            "source_station_id": source["id"],
            "destination_station_id": destination["id"],
            "departure_time": "08:00:00",
            "arrival_time": "10:00:00",
            "total_seats": 10
        }
    ).json()

    # Create schedule
    schedule = client.post(
        "/schedules/",
        json={
            "train_id": train["id"],
            "journey_date": (
                india_today() + timedelta(days=30)
            ).isoformat(),
            "tatkal_seat_count": 5
        }
    ).json()

    # Select an available Tatkal seat
    seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    tatkal_seat = next(
        seat for seat in seats
        if seat["quota_type"] == "TATKAL"
    )

    # Owner creates a booking
    booking = client.post(
        "/bookings/",
        headers=owner_headers,
        json={
            "schedule_id": schedule["id"],
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Owner Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": tatkal_seat["id"]
                }
            ]
        }
    )

    assert booking.status_code == 201

    reference = booking.json()["booking_reference"]

    # Another user attempts to access the booking
    response = client.get(
        f"/bookings/{reference}",
        headers=other_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Booking not found"
def test_my_bookings_returns_empty_list(client):
    # Register user
    client.post(
        "/users/register",
        json={
            "full_name": "New User",
            "email": "newuser@example.com",
            "password": "TestPass123"
        }
    )

    # Login
    login = client.post(
        "/users/login",
        json={
            "email": "newuser@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]

    # Fetch booking history
    response = client.get(
        "/bookings/my-bookings",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json() == []
def test_booking_with_invalid_passenger_age(client):
    # Register user
    client.post(
        "/users/register",
        json={
            "full_name": "Invalid Age Tester",
            "email": "invalidage@example.com",
            "password": "TestPass123"
        }
    )

    # Login
    login = client.post(
        "/users/login",
        json={
            "email": "invalidage@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]

    # Attempt booking with age zero
    response = client.post(
        "/bookings/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "schedule_id": 1,
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Invalid Age Passenger",
                    "age": 0,
                    "gender": "FEMALE",
                    "seat_id": 1
                }
            ]
        }
    )

    assert response.status_code == 422
def test_booking_with_invalid_passenger_gender(client):
    # Register user
    client.post(
        "/users/register",
        json={
            "full_name": "Invalid Gender Tester",
            "email": "invalidgender@example.com",
            "password": "TestPass123"
        }
    )

    # Login
    login = client.post(
        "/users/login",
        json={
            "email": "invalidgender@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]

    # Attempt booking with an unsupported gender
    response = client.post(
        "/bookings/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "schedule_id": 1,
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Test Passenger",
                    "age": 22,
                    "gender": "UNKNOWN",
                    "seat_id": 1
                }
            ]
        }
    )

    assert response.status_code == 422
def test_booking_with_invalid_passenger_name(client):
    # Register user
    client.post(
        "/users/register",
        json={
            "full_name": "Name Tester",
            "email": "invalidname@example.com",
            "password": "TestPass123"
        }
    )

    # Login
    login = client.post(
        "/users/login",
        json={
            "email": "invalidname@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]

    # Attempt booking with a one-character passenger name
    response = client.post(
        "/bookings/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "schedule_id": 1,
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "A",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": 1
                }
            ]
        }
    )

    assert response.status_code == 422
def test_booking_with_empty_passenger_list(client):
    # Register user
    client.post(
        "/users/register",
        json={
            "full_name": "Empty Booking Tester",
            "email": "emptybooking@example.com",
            "password": "TestPass123"
        }
    )

    # Login
    login = client.post(
        "/users/login",
        json={
            "email": "emptybooking@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]

    # Attempt booking without passengers
    response = client.post(
        "/bookings/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "schedule_id": 1,
            "quota_type": "TATKAL",
            "passengers": []
        }
    )

    assert response.status_code == 422
def test_booking_with_invalid_seat_id(client):
    # Register user
    client.post(
        "/users/register",
        json={
            "full_name": "Invalid Seat Tester",
            "email": "invalidseat@example.com",
            "password": "TestPass123"
        }
    )

    # Login
    login = client.post(
        "/users/login",
        json={
            "email": "invalidseat@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]

    # Attempt booking with a negative seat ID
    response = client.post(
        "/bookings/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "schedule_id": 1,
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Test Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": -1
                }
            ]
        }
    )

    assert response.status_code == 422
def test_booking_with_nonexistent_seat_id(client):
    from datetime import timedelta
    from app.core.date_utils import india_today

    # Register and login
    client.post(
        "/users/register",
        json={
            "full_name": "Missing Seat Tester",
            "email": "missingseat@example.com",
            "password": "TestPass123"
        }
    )

    login = client.post(
        "/users/login",
        json={
            "email": "missingseat@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create stations
    source = client.post(
        "/stations/",
        json={
            "station_code": "HYDT",
            "station_name": "Hyderabad Test",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    ).json()

    destination = client.post(
        "/stations/",
        json={
            "station_code": "SCT",
            "station_name": "Secunderabad Test",
            "city": "Secunderabad",
            "state": "Telangana"
        }
    ).json()

    # Create train
    train = client.post(
        "/trains/",
        json={
            "train_number": "AT900042",
            "train_name": "Missing Seat Express",
            "source_station_id": source["id"],
            "destination_station_id": destination["id"],
            "departure_time": "08:00:00",
            "arrival_time": "10:00:00",
            "total_seats": 10
        }
    ).json()

    # Create schedule
    schedule = client.post(
        "/schedules/",
        json={
            "train_id": train["id"],
            "journey_date": (
                india_today() + timedelta(days=30)
            ).isoformat(),
            "tatkal_seat_count": 5
        }
    ).json()

    # Attempt booking with a seat ID that does not exist
    response = client.post(
        "/bookings/",
        headers=headers,
        json={
            "schedule_id": schedule["id"],
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Test Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": 99999
                }
            ]
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == (
        "One or more seats were not found in this schedule"
    )
def test_booking_with_invalid_quota_type(client):
    # Register user
    client.post(
        "/users/register",
        json={
            "full_name": "Invalid Quota Tester",
            "email": "invalidquota@example.com",
            "password": "TestPass123"
        }
    )

    # Login
    login = client.post(
        "/users/login",
        json={
            "email": "invalidquota@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]

    # Attempt booking with an unsupported quota
    response = client.post(
        "/bookings/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "schedule_id": 1,
            "quota_type": "PREMIUM",
            "passengers": [
                {
                    "passenger_name": "Test Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": 1
                }
            ]
        }
    )

    assert response.status_code == 422
def test_user_cannot_cancel_another_users_booking(client):
    from datetime import timedelta
    from app.core.date_utils import india_today

    # Register two users
    for name, email in [
        ("Booking Owner", "cancelowner@example.com"),
        ("Other User", "cancelother@example.com")
    ]:
        response = client.post(
            "/users/register",
            json={
                "full_name": name,
                "email": email,
                "password": "TestPass123"
            }
        )
        assert response.status_code == 201

    # Login both users
    owner_login = client.post(
        "/users/login",
        json={
            "email": "cancelowner@example.com",
            "password": "TestPass123"
        }
    )

    other_login = client.post(
        "/users/login",
        json={
            "email": "cancelother@example.com",
            "password": "TestPass123"
        }
    )

    owner_headers = {
        "Authorization": f"Bearer {owner_login.json()['access_token']}"
    }

    other_headers = {
        "Authorization": f"Bearer {other_login.json()['access_token']}"
    }

    # Create stations
    source = client.post(
        "/stations/",
        json={
            "station_code": "HYDT",
            "station_name": "Hyderabad Test",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    ).json()

    destination = client.post(
        "/stations/",
        json={
            "station_code": "SCT",
            "station_name": "Secunderabad Test",
            "city": "Secunderabad",
            "state": "Telangana"
        }
    ).json()

    # Create train
    train = client.post(
        "/trains/",
        json={
            "train_number": "AT900043",
            "train_name": "Ownership Test Express",
            "source_station_id": source["id"],
            "destination_station_id": destination["id"],
            "departure_time": "08:00:00",
            "arrival_time": "10:00:00",
            "total_seats": 10
        }
    ).json()

    # Create schedule
    schedule = client.post(
        "/schedules/",
        json={
            "train_id": train["id"],
            "journey_date": (
                india_today() + timedelta(days=30)
            ).isoformat(),
            "tatkal_seat_count": 5
        }
    ).json()

    # Get an available Tatkal seat
    seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    tatkal_seat = next(
        seat for seat in seats
        if seat["quota_type"] == "TATKAL"
    )

    # Owner creates a booking
    booking = client.post(
        "/bookings/",
        headers=owner_headers,
        json={
            "schedule_id": schedule["id"],
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Owner Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": tatkal_seat["id"]
                }
            ]
        }
    )

    assert booking.status_code == 201

    reference = booking.json()["booking_reference"]

    # Another user attempts cancellation
    response = client.post(
        f"/bookings/{reference}/cancel",
        headers=other_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Booking not found"
def test_user_can_only_see_their_own_bookings(client):
    from datetime import timedelta
    from app.core.date_utils import india_today

    # Register two users
    for name, email in [
        ("History Owner", "historyowner@example.com"),
        ("Other User", "historyother@example.com")
    ]:
        response = client.post(
            "/users/register",
            json={
                "full_name": name,
                "email": email,
                "password": "TestPass123"
            }
        )
        assert response.status_code == 201

    # Login both users
    owner_login = client.post(
        "/users/login",
        json={
            "email": "historyowner@example.com",
            "password": "TestPass123"
        }
    )

    other_login = client.post(
        "/users/login",
        json={
            "email": "historyother@example.com",
            "password": "TestPass123"
        }
    )

    owner_headers = {
        "Authorization": f"Bearer {owner_login.json()['access_token']}"
    }

    other_headers = {
        "Authorization": f"Bearer {other_login.json()['access_token']}"
    }

    # Create stations
    source = client.post(
        "/stations/",
        json={
            "station_code": "HYDT",
            "station_name": "Hyderabad Test",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    ).json()

    destination = client.post(
        "/stations/",
        json={
            "station_code": "SCT",
            "station_name": "Secunderabad Test",
            "city": "Secunderabad",
            "state": "Telangana"
        }
    ).json()

    # Create train and schedule
    train = client.post(
        "/trains/",
        json={
            "train_number": "AT900044",
            "train_name": "History Isolation Express",
            "source_station_id": source["id"],
            "destination_station_id": destination["id"],
            "departure_time": "08:00:00",
            "arrival_time": "10:00:00",
            "total_seats": 10
        }
    ).json()

    schedule = client.post(
        "/schedules/",
        json={
            "train_id": train["id"],
            "journey_date": (
                india_today() + timedelta(days=30)
            ).isoformat(),
            "tatkal_seat_count": 5
        }
    ).json()

    # Get an available Tatkal seat
    seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    tatkal_seat = next(
        seat for seat in seats
        if seat["quota_type"] == "TATKAL"
    )

    # Owner creates a booking
    booking = client.post(
        "/bookings/",
        headers=owner_headers,
        json={
            "schedule_id": schedule["id"],
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Owner Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": tatkal_seat["id"]
                }
            ]
        }
    )

    assert booking.status_code == 201

    # Check owner's booking history
    owner_history = client.get(
        "/bookings/my-bookings",
        headers=owner_headers
    )

    assert owner_history.status_code == 200
    assert len(owner_history.json()) == 1

    # Check the other user's booking history
    other_history = client.get(
        "/bookings/my-bookings",
        headers=other_headers
    )

    assert other_history.status_code == 200
    assert other_history.json() == []
def test_booking_seat_from_different_schedule(client):
    from datetime import timedelta
    from app.core.date_utils import india_today

    # Register and login
    client.post(
        "/users/register",
        json={
            "full_name": "Schedule Seat Tester",
            "email": "scheduleSeat@example.com",
            "password": "TestPass123"
        }
    )

    login = client.post(
        "/users/login",
        json={
            "email": "scheduleSeat@example.com",
            "password": "TestPass123"
        }
    )

    headers = {
        "Authorization": f"Bearer {login.json()['access_token']}"
    }

    # Create stations
    source = client.post(
        "/stations/",
        json={
            "station_code": "HYDT",
            "station_name": "Hyderabad Test",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    ).json()

    destination = client.post(
        "/stations/",
        json={
            "station_code": "SCT",
            "station_name": "Secunderabad Test",
            "city": "Secunderabad",
            "state": "Telangana"
        }
    ).json()

    # Create two different trains
    schedules = []

    for number in ["AT900051", "AT900052"]:
        train = client.post(
            "/trains/",
            json={
                "train_number": number,
                "train_name": "Schedule Test Express",
                "source_station_id": source["id"],
                "destination_station_id": destination["id"],
                "departure_time": "08:00:00",
                "arrival_time": "10:00:00",
                "total_seats": 10
            }
        ).json()

        schedule = client.post(
            "/schedules/",
            json={
                "train_id": train["id"],
                "journey_date": (
                    india_today() + timedelta(days=30)
                ).isoformat(),
                "tatkal_seat_count": 5
            }
        ).json()

        schedules.append(schedule)

    # Select a Tatkal seat from the second schedule
    foreign_seats = client.get(
        f"/schedules/{schedules[1]['id']}/seats"
    ).json()

    foreign_seat = next(
        seat for seat in foreign_seats
        if seat["quota_type"] == "TATKAL"
    )

    # Attempt to book that seat under the first schedule
    response = client.post(
        "/bookings/",
        headers=headers,
        json={
            "schedule_id": schedules[0]["id"],
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Test Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": foreign_seat["id"]
                }
            ]
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == (
        "One or more seats were not found in this schedule"
    )
def test_booking_with_passenger_age_above_limit(client):
    # Register user
    client.post(
        "/users/register",
        json={
            "full_name": "Age Limit Tester",
            "email": "agelimit@example.com",
            "password": "TestPass123"
        }
    )

    # Login
    login = client.post(
        "/users/login",
        json={
            "email": "agelimit@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]

    # Attempt booking with age 121
    response = client.post(
        "/bookings/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "schedule_id": 1,
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Age Limit Passenger",
                    "age": 121,
                    "gender": "FEMALE",
                    "seat_id": 1
                }
            ]
        }
    )

    assert response.status_code == 422
def test_booking_with_invalid_schedule_id(client):
    # Register user
    client.post(
        "/users/register",
        json={
            "full_name": "Invalid Schedule Tester",
            "email": "invalidschedule@example.com",
            "password": "TestPass123"
        }
    )

    # Login
    login = client.post(
        "/users/login",
        json={
            "email": "invalidschedule@example.com",
            "password": "TestPass123"
        }
    )

    token = login.json()["access_token"]

    # Attempt booking with schedule ID zero
    response = client.post(
        "/bookings/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "schedule_id": 0,
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Test Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": 1
                }
            ]
        }
    )

    assert response.status_code == 422
def test_multiple_seat_booking_fails_atomically(client):
    from datetime import timedelta
    from app.core.date_utils import india_today

    # Register and login
    client.post(
        "/users/register",
        json={
            "full_name": "Atomicity Tester",
            "email": "atomicity@example.com",
            "password": "TestPass123"
        }
    )

    login = client.post(
        "/users/login",
        json={
            "email": "atomicity@example.com",
            "password": "TestPass123"
        }
    )

    headers = {
        "Authorization": f"Bearer {login.json()['access_token']}"
    }

    # Create stations
    source = client.post(
        "/stations/",
        json={
            "station_code": "HYDT",
            "station_name": "Hyderabad Test",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    ).json()

    destination = client.post(
        "/stations/",
        json={
            "station_code": "SCT",
            "station_name": "Secunderabad Test",
            "city": "Secunderabad",
            "state": "Telangana"
        }
    ).json()

    # Create train
    train = client.post(
        "/trains/",
        json={
            "train_number": "AT900055",
            "train_name": "Atomicity Test Express",
            "source_station_id": source["id"],
            "destination_station_id": destination["id"],
            "departure_time": "08:00:00",
            "arrival_time": "10:00:00",
            "total_seats": 10
        }
    ).json()

    # Create schedule
    schedule = client.post(
        "/schedules/",
        json={
            "train_id": train["id"],
            "journey_date": (
                india_today() + timedelta(days=30)
            ).isoformat(),
            "tatkal_seat_count": 5
        }
    ).json()

    # Get two Tatkal seats
    seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    tatkal_seats = [
        seat for seat in seats
        if seat["quota_type"] == "TATKAL"
    ][:2]

    available_seat = tatkal_seats[0]
    seat_to_book = tatkal_seats[1]

    # First, book the second seat
    first_booking = client.post(
        "/bookings/",
        headers=headers,
        json={
            "schedule_id": schedule["id"],
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "First Passenger",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": seat_to_book["id"]
                }
            ]
        }
    )

    assert first_booking.status_code == 201

    # Now request one available seat and one already-booked seat
    second_booking = client.post(
        "/bookings/",
        headers=headers,
        json={
            "schedule_id": schedule["id"],
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Second Passenger",
                    "age": 24,
                    "gender": "MALE",
                    "seat_id": available_seat["id"]
                },
                {
                    "passenger_name": "Third Passenger",
                    "age": 25,
                    "gender": "FEMALE",
                    "seat_id": seat_to_book["id"]
                }
            ]
        }
    )

    assert second_booking.status_code == 409

    # Verify the first seat is still available
    updated_seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    available_seat_after = next(
        seat for seat in updated_seats
        if seat["id"] == available_seat["id"]
    )

    assert available_seat_after["status"] == "AVAILABLE"
def test_cancel_multiple_passenger_booking_releases_all_seats(client):
    from datetime import timedelta
    from app.core.date_utils import india_today

    # Register and login
    client.post(
        "/users/register",
        json={
            "full_name": "Multi Cancel Tester",
            "email": "multicancel@example.com",
            "password": "TestPass123"
        }
    )

    login = client.post(
        "/users/login",
        json={
            "email": "multicancel@example.com",
            "password": "TestPass123"
        }
    )

    headers = {
        "Authorization": f"Bearer {login.json()['access_token']}"
    }

    # Create stations
    source = client.post(
        "/stations/",
        json={
            "station_code": "HYDT",
            "station_name": "Hyderabad Test",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    ).json()

    destination = client.post(
        "/stations/",
        json={
            "station_code": "SCT",
            "station_name": "Secunderabad Test",
            "city": "Secunderabad",
            "state": "Telangana"
        }
    ).json()

    # Create train
    train = client.post(
        "/trains/",
        json={
            "train_number": "AT900056",
            "train_name": "Multi Cancel Express",
            "source_station_id": source["id"],
            "destination_station_id": destination["id"],
            "departure_time": "08:00:00",
            "arrival_time": "10:00:00",
            "total_seats": 10
        }
    ).json()

    # Create schedule
    schedule = client.post(
        "/schedules/",
        json={
            "train_id": train["id"],
            "journey_date": (
                india_today() + timedelta(days=30)
            ).isoformat(),
            "tatkal_seat_count": 5
        }
    ).json()

    # Select two Tatkal seats
    seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    tatkal_seats = [
        seat for seat in seats
        if seat["quota_type"] == "TATKAL"
    ][:2]

    # Book both seats
    booking = client.post(
        "/bookings/",
        headers=headers,
        json={
            "schedule_id": schedule["id"],
            "quota_type": "TATKAL",
            "passengers": [
                {
                    "passenger_name": "Passenger One",
                    "age": 22,
                    "gender": "FEMALE",
                    "seat_id": tatkal_seats[0]["id"]
                },
                {
                    "passenger_name": "Passenger Two",
                    "age": 24,
                    "gender": "MALE",
                    "seat_id": tatkal_seats[1]["id"]
                }
            ]
        }
    )

    assert booking.status_code == 201

    reference = booking.json()["booking_reference"]

    # Cancel the booking
    cancellation = client.post(
        f"/bookings/{reference}/cancel",
        headers=headers
    )

    assert cancellation.status_code == 200
    assert cancellation.json()["status"] == "CANCELLED"

    # Verify both seats are available again
    updated_seats = client.get(
        f"/schedules/{schedule['id']}/seats"
    ).json()

    for selected_seat in tatkal_seats:
        released_seat = next(
            seat for seat in updated_seats
            if seat["id"] == selected_seat["id"]
        )

        assert released_seat["status"] == "AVAILABLE"
def test_get_my_bookings_without_token(client):

    response = client.get("/bookings/my-bookings")

    assert response.status_code in [401, 403]
def test_get_booking_without_token(client):
    response = client.get(
        "/bookings/TKTNONEXISTENT"
    )

    assert response.status_code in [401, 403]