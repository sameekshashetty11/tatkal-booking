def test_create_train_success(client):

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

    assert source_response.status_code == 201
    source_id = source_response.json()["id"]

    # Create destination station
    destination_response = client.post(
        "/stations/",
        json={
            "station_name": "Secunderabad Test",
            "station_code": "SCT",
            "city": "Secunderabad",
            "state": "Telangana"
        }
    )

    assert destination_response.status_code == 201
    destination_id = destination_response.json()["id"]

    # Create train
    response = client.post(
        "/trains/",
        json={
            "train_number": "AT900001",
            "train_name": "Automated Test Express",
            "source_station_id": source_id,
            "destination_station_id": destination_id,
            "departure_time": "08:00:00",
            "arrival_time": "12:00:00",
            "total_seats": 100
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["train_number"] == "AT900001"
    assert data["train_name"] == "Automated Test Express"
    assert data["source_station_id"] == source_id
    assert data["destination_station_id"] == destination_id
    assert data["total_seats"] == 100
def test_duplicate_train_number(client):

    # Create source station
    source_response = client.post(
        "/stations/",
        json={
            "station_name": "Source Test",
            "station_code": "SRC",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    )

    source_id = source_response.json()["id"]

    # Create destination station
    destination_response = client.post(
        "/stations/",
        json={
            "station_name": "Destination Test",
            "station_code": "DST",
            "city": "Vijayawada",
            "state": "Andhra Pradesh"
        }
    )

    destination_id = destination_response.json()["id"]

    train_data = {
        "train_number": "AT900002",
        "train_name": "Duplicate Test Express",
        "source_station_id": source_id,
        "destination_station_id": destination_id,
        "departure_time": "08:00:00",
        "arrival_time": "12:00:00",
        "total_seats": 100
    }

    # Create the first train
    first_response = client.post(
        "/trains/",
        json=train_data
    )

    assert first_response.status_code == 201

    # Attempt to create the same train again
    second_response = client.post(
        "/trains/",
        json=train_data
    )

    assert second_response.status_code == 409

    assert second_response.json()["detail"] == (
        "Train number already exists"
    )
def test_get_train_by_number(client):

    # Create source station
    source_response = client.post(
        "/stations/",
        json={
            "station_name": "Hyderabad Test",
            "station_code": "HYD1",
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
            "station_code": "VJA1",
            "city": "Vijayawada",
            "state": "Andhra Pradesh"
        }
    )

    destination_id = destination_response.json()["id"]

    # Create train
    client.post(
        "/trains/",
        json={
            "train_number": "AT900003",
            "train_name": "Search Test Express",
            "source_station_id": source_id,
            "destination_station_id": destination_id,
            "departure_time": "08:00:00",
            "arrival_time": "12:00:00",
            "total_seats": 100
        }
    )

    # Retrieve train by number
    response = client.get("/trains/AT900003")

    assert response.status_code == 200

    data = response.json()

    assert data["train_number"] == "AT900003"
    assert data["train_name"] == "Search Test Express"
def test_get_nonexistent_train(client):

    response = client.get("/trains/INVALID999")

    assert response.status_code == 404

    assert response.json()["detail"] == "Train not found"