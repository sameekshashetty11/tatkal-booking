from datetime import timedelta
from app.core.date_utils import india_today
def test_create_schedule_and_generate_seats(client):

    # Create source station
    source_response = client.post(
        "/stations/",
        json={
            "station_name": "Hyderabad Test",
            "station_code": "HYDT",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    )

    source_id = source_response.json()["id"]

    # Create destination station
    destination_response = client.post(
        "/stations/",
        json={
            "station_name": "Vijayawada Test",
            "station_code": "VJAT",
            "city": "Vijayawada",
            "state": "Andhra Pradesh"
        }
    )

    destination_id = destination_response.json()["id"]

    # Create train
    train_response = client.post(
        "/trains/",
        json={
            "train_number": "AT900010",
            "train_name": "Schedule Test Express",
            "source_station_id": source_id,
            "destination_station_id": destination_id,
            "departure_time": "08:00:00",
            "arrival_time": "12:00:00",
            "total_seats": 100
        }
    )

    assert train_response.status_code == 201

    train_id = train_response.json()["id"]

    # Create future schedule
    schedule_response = client.post(
        "/schedules/",
        json={
            "train_id": train_id,
            "journey_date": "2027-01-15",
            "tatkal_seat_count": 20
        }
    )

    assert schedule_response.status_code == 201

    schedule_id = schedule_response.json()["id"]

    # Fetch automatically generated seats
    seats_response = client.get(
        f"/schedules/{schedule_id}/seats"
    )

    assert seats_response.status_code == 200

    seats = seats_response.json()

    # Verify total seat count
    assert len(seats) == 100

    # Verify quota distribution
    tatkal_count = sum(
        seat["quota_type"] == "TATKAL"
        for seat in seats
    )

    general_count = sum(
        seat["quota_type"] == "GENERAL"
        for seat in seats
    )

    assert tatkal_count == 20
    assert general_count == 80

    # Verify all seats are initially available
    assert all(
        seat["status"] == "AVAILABLE"
        for seat in seats
    )
def test_duplicate_schedule(client):

    # Create source station
    source_response = client.post(
        "/stations/",
        json={
            "station_name": "Source Station",
            "station_code": "SRC1",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    )

    source_id = source_response.json()["id"]

    # Create destination station
    destination_response = client.post(
        "/stations/",
        json={
            "station_name": "Destination Station",
            "station_code": "DST1",
            "city": "Vijayawada",
            "state": "Andhra Pradesh"
        }
    )

    destination_id = destination_response.json()["id"]

    # Create train
    train_response = client.post(
        "/trains/",
        json={
            "train_number": "AT900011",
            "train_name": "Duplicate Schedule Test",
            "source_station_id": source_id,
            "destination_station_id": destination_id,
            "departure_time": "08:00:00",
            "arrival_time": "12:00:00",
            "total_seats": 100
        }
    )

    train_id = train_response.json()["id"]

    schedule_data = {
        "train_id": train_id,
        "journey_date": "2027-01-16",
        "tatkal_seat_count": 20
    }

    # Create first schedule
    first_response = client.post(
        "/schedules/",
        json=schedule_data
    )

    assert first_response.status_code == 201

    # Attempt duplicate schedule
    second_response = client.post(
        "/schedules/",
        json=schedule_data
    )

    assert second_response.status_code == 409

    assert second_response.json()["detail"] == (
        "Schedule already exists for this date"
    )
def test_schedule_with_nonexistent_train(client):

    response = client.post(
        "/schedules/",
        json={
            "train_id": 99999,
            "journey_date": "2027-01-17",
            "tatkal_seat_count": 20
        }
    )

    assert response.status_code == 404

    assert response.json()["detail"] == "Train not found"
def test_tatkal_seats_exceed_total_seats(client):

    # Create source station
    source_response = client.post(
        "/stations/",
        json={
            "station_name": "Source Station",
            "station_code": "SRC2",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    )

    source_id = source_response.json()["id"]

    # Create destination station
    destination_response = client.post(
        "/stations/",
        json={
            "station_name": "Destination Station",
            "station_code": "DST2",
            "city": "Vijayawada",
            "state": "Andhra Pradesh"
        }
    )

    destination_id = destination_response.json()["id"]

    # Create train with 100 total seats
    train_response = client.post(
        "/trains/",
        json={
            "train_number": "AT900012",
            "train_name": "Quota Validation Express",
            "source_station_id": source_id,
            "destination_station_id": destination_id,
            "departure_time": "08:00:00",
            "arrival_time": "12:00:00",
            "total_seats": 100
        }
    )

    train_id = train_response.json()["id"]

    # Attempt to create schedule with 101 Tatkal seats
    response = client.post(
        "/schedules/",
        json={
            "train_id": train_id,
            "journey_date": "2027-01-18",
            "tatkal_seat_count": 101
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Tatkal seats cannot exceed total seats"
    )
def test_negative_tatkal_seat_count(client):

    response = client.post(
        "/schedules/",
        json={
            "train_id": 1,
            "journey_date": "2027-01-19",
            "tatkal_seat_count": -5
        }
    )

    assert response.status_code == 422
def test_create_schedule_with_past_date(client):

    # Create source station
    source_response = client.post(
        "/stations/",
        json={
            "station_name": "Past Source",
            "station_code": "PSRC",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    )

    source_id = source_response.json()["id"]

    # Create destination station
    destination_response = client.post(
        "/stations/",
        json={
            "station_name": "Past Destination",
            "station_code": "PDST",
            "city": "Vijayawada",
            "state": "Andhra Pradesh"
        }
    )

    destination_id = destination_response.json()["id"]

    # Create train
    train_response = client.post(
        "/trains/",
        json={
            "train_number": "AT900013",
            "train_name": "Past Date Test Express",
            "source_station_id": source_id,
            "destination_station_id": destination_id,
            "departure_time": "08:00:00",
            "arrival_time": "12:00:00",
            "total_seats": 100
        }
    )

    train_id = train_response.json()["id"]

    # Attempt to create a schedule for yesterday
    response = client.post(
        "/schedules/",
        json={
            "train_id": train_id,
            "journey_date": "2026-12-27",
            "tatkal_seat_count": 20
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Journey date cannot be in the past"
    )
def test_search_trains_with_past_date(client):

    # Calculate yesterday using Indian Standard Time
    yesterday = (
        india_today() - timedelta(days=1)
    ).isoformat()

    response = client.get(
        "/schedules/search",
        params={
            "source": "HYD",
            "destination": "SC",
            "journey_date": yesterday,
            "quota": "TATKAL"
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Cannot search for trains on a past date"
    )
def test_search_trains_with_same_source_destination(client):
    future_date = (india_today() + timedelta(days=10)).isoformat()

    response = client.get(
        "/schedules/search",
        params={
            "source": "HYD",
            "destination": "HYD",
            "journey_date": future_date,
            "quota": "TATKAL"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Source and destination cannot be the same"
def test_search_trains_with_invalid_quota(client):
    future_date = (india_today() + timedelta(days=10)).isoformat()

    response = client.get(
        "/schedules/search",
        params={
            "source": "HYD",
            "destination": "SC",
            "journey_date": future_date,
            "quota": "PREMIUM"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Quota must be TATKAL or GENERAL"
def test_search_trains_with_invalid_date_format(client):
    response = client.get(
        "/schedules/search",
        params={
            "source": "HYD",
            "destination": "SC",
            "journey_date": "not-a-date",
            "quota": "TATKAL"
        }
    )

    assert response.status_code == 422
def test_search_trains_with_no_results(client):
    future_date = (india_today() + timedelta(days=30)).isoformat()

    response = client.get(
        "/schedules/search",
        params={
            "source": "HYD",
            "destination": "SC",
            "journey_date": future_date,
            "quota": "TATKAL"
        }
    )

    assert response.status_code == 200
    assert response.json()["total_trains"] == 0
    assert response.json()["trains"] == []
def test_get_schedule_seat_availability(client):
    future_date = (india_today() + timedelta(days=30)).isoformat()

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

    train = client.post(
        "/trains/",
        json={
            "train_number": "AT900021",
            "train_name": "Availability Test Express",
            "source_station_id": source["id"],
            "destination_station_id": destination["id"],
            "departure_time": "08:00:00",
            "arrival_time": "10:00:00",
            "total_seats": 100
        }
    ).json()

    schedule = client.post(
        "/schedules/",
        json={
            "train_id": train["id"],
            "journey_date": future_date,
            "tatkal_seat_count": 20
        }
    ).json()

    response = client.get(
        f"/schedules/{schedule['id']}/availability"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_seats"] == 100
    assert data["tatkal_total"] == 20
    assert data["tatkal_available"] == 20
    assert data["general_total"] == 80
    assert data["general_available"] == 80
    assert data["total_available"] == 100
    assert data["total_booked"] == 0