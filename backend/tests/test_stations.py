def test_create_station_success(client):

    response = client.post(
        "/stations/",
        json={
            "station_name": "Test Railway Station",
            "station_code": "TST",
            "city": "Test City",
            "state": "Test State"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["station_name"] == "Test Railway Station"
    assert data["station_code"] == "TST"
    assert data["city"] == "Test City"
    assert data["state"] == "Test State"

    assert "id" in data
def test_duplicate_station_code(client):

    station_data = {
        "station_name": "Test Station",
        "station_code": "DUP",
        "city": "Test City",
        "state": "Telangana"
    }

    # First station registration
    first_response = client.post(
        "/stations/",
        json=station_data
    )

    assert first_response.status_code == 201

    # Attempt duplicate registration
    second_response = client.post(
        "/stations/",
        json=station_data
    )

    assert second_response.status_code == 409

    assert second_response.json()["detail"] == (
        "Station code already exists"
    )
def test_get_all_stations(client):

    # Create a station first
    client.post(
        "/stations/",
        json={
            "station_name": "Hyderabad Test Station",
            "station_code": "HYDT",
            "city": "Hyderabad",
            "state": "Telangana"
        }
    )

    # Retrieve all stations
    response = client.get("/stations/")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) == 1

    assert data[0]["station_code"] == "HYDT"
    assert data[0]["station_name"] == "Hyderabad Test Station"