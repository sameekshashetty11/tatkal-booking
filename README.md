# 🚆 Tatkal Ticket Booking System

A full-stack railway ticket booking application built using **FastAPI, PostgreSQL, HTML, CSS, Bootstrap and JavaScript**.

The system allows users to register, log in, search trains, view seat availability, select seats, book tickets, view booking history and cancel bookings.

A key feature is concurrency-aware seat allocation using database row locking to prevent multiple users from successfully booking the same seat.

---

## 📌 Project Overview

The Tatkal Ticket Booking System is designed to simulate an online railway reservation platform.

Users can register and authenticate themselves, search trains based on source, destination and journey date, select available seats and book tickets. The application also supports passenger details, booking history and ticket cancellation.

The backend uses FastAPI to expose REST APIs and PostgreSQL for persistent data storage. SQLAlchemy ORM manages database operations, while JWT authentication protects user-specific endpoints.

The project also incorporates validation for journey dates, passenger details, seat availability and booking quotas.

## 📸 Application Screenshots

### Homepage

![Homepage](screenshots/homepage.png)

### Train Search

![Train Search](screenshots/train-search.png)

### Seat Selection

![Seat Selection](screenshots/seat-selection.png)

### Booking History

![Booking History](screenshots/booking-history.png)

---

## ✨ Features

### 1. User Authentication

- User registration and login.
- Secure password hashing using pwdlib.
- JWT-based authentication.
- Retrieve the currently logged-in user's profile.
- Protected booking and cancellation endpoints.

### 2. Train Management

- Add and view railway stations.
- Add and retrieve train details.
- Search trains using source, destination and journey date.
- Search using station code, station name or city.
- Validate journey dates and train departure times.

### 3. Seat Management

- Automatically generate seat inventory for every train schedule.
- Separate Tatkal and General quotas.
- Display available and booked seats.
- Retrieve seat availability by schedule.
- Validate seat ownership against the selected schedule.

### 4. Ticket Booking

- Select one or more available seats.
- Enter passenger details.
- Generate a unique booking reference.
- Prevent duplicate seat selection.
- Validate passenger age, name and gender.
- Validate selected booking quota against seat quota.
- Prevent multiple bookings of an already-booked seat.
- Store booking and passenger information in PostgreSQL.

### 5. Booking Management

- View personal booking history.
- Retrieve booking details using a unique booking reference.
- Cancel confirmed bookings.
- Release seats automatically after cancellation.
- Prevent repeated cancellation.
- Restrict booking access to the respective user.

### 6. Concurrency Handling

- Use SQLAlchemy's `with_for_update()` to lock selected seat rows during booking.
- Check seat availability before confirming a booking.
- Perform booking, passenger creation and seat updates within a database transaction.
- Prevent duplicate seat allocation when concurrent requests target the same seat.

---

## 🛠️ Technologies Used

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| UI Framework | Bootstrap 5 |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Authentication | JWT |
| Password Hashing | pwdlib |
| API Testing | Swagger UI |
| Automated Testing | Pytest, FastAPI TestClient, HTTPX |
| Test Database | SQLite |
| Development Tools | VS Code, pgAdmin, Git, Postman |

---

## 🏗️ Project Architecture

The application follows a client-server architecture.

```text
                  USER
                    |
                    v
          FRONTEND APPLICATION
          HTML, CSS, Bootstrap,
              JavaScript
                    |
                    | HTTP Requests
                    v
             FASTAPI BACKEND
                    |
          ---------------------
          |         |         |
          v         v         v
        Routes   Services  Security
          |         |         |
          ---------------------
                    |
                    v
             SQLAlchemy ORM
                    |
                    v
              POSTGRESQL DB
```

### Backend Architecture

The backend follows a modular structure:

- **Routes:** Handle incoming API requests and responses.
- **Schemas:** Validate incoming request data and structure API responses.
- **Models:** Define database tables and relationships.
- **Services:** Contain business logic for authentication and booking operations.
- **Core:** Contains authentication dependencies, security utilities and date-related utilities.
- **Database:** Manages database connection, session and declarative base configuration.

---

## 📂 Project Structure

```text
tatkal-booking/
│
├── backend/
│   │
│   ├── app/
│   │   │
│   │   ├── core/
│   │   │   ├── dependencies.py
│   │   │   ├── security.py
│   │   │   └── date_utils.py
│   │   │
│   │   ├── database/
│   │   │   ├── base.py
│   │   │   ├── connection.py
│   │   │   └── session.py
│   │   │
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── station.py
│   │   │   ├── train.py
│   │   │   ├── schedule.py
│   │   │   ├── seat.py
│   │   │   ├── booking.py
│   │   │   └── passenger.py
│   │   │
│   │   ├── routes/
│   │   │   ├── users.py
│   │   │   ├── stations.py
│   │   │   ├── trains.py
│   │   │   ├── schedules.py
│   │   │   └── bookings.py
│   │   │
│   │   ├── schemas/
│   │   │   ├── user.py
│   │   │   ├── station.py
│   │   │   ├── train.py
│   │   │   ├── schedule.py
│   │   │   ├── seat.py
│   │   │   ├── booking.py
│   │   │   └── passenger.py
│   │   │
│   │   ├── services/
│   │   │   ├── user_service.py
│   │   │   └── booking_service.py
│   │   │
│   │   └── main.py
│   │
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_bookings.py
│   │   ├── test_health.py
│   │   ├── test_schedules.py
│   │   ├── test_stations.py
│   │   ├── test_trains.py
│   │   └── test_users.py
│   │
│   ├── .env.example
│   ├── pytest.ini
│   ├── requirements.txt
│   └── requirements-dev.txt
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── .gitignore
└── README.md
```

---

## ⚙️ Installation and Setup

### Prerequisites

Install the following:

- Python
- PostgreSQL
- pgAdmin
- Visual Studio Code
- Live Server extension for VS Code
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/sameekshashetty11/tatkal-booking.git
```

Navigate into the project:

```bash
cd tatkal-booking
```

### 2. Create the PostgreSQL Database

Open pgAdmin and create a database named:

```text
tatkal_db
```

### 3. Set Up the Backend

Navigate to the backend directory:

```powershell
cd backend
```

Create a virtual environment:

```powershell
python -m venv venv
```

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Install application dependencies:

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Open `backend/.env` and configure your PostgreSQL credentials:

```env
DB_USER=your_postgres_username
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=tatkal_db

SECRET_KEY=your_generated_secret_key
```

Generate a secure secret key using:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

**Important:** Never upload your actual `.env` file or secret keys to GitHub.

### 5. Start the FastAPI Backend

From the backend directory, run:

```powershell
python -m uvicorn app.main:app --reload
```

Backend address:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Start the Frontend

Open the project in VS Code.

Navigate to:

```text
frontend/index.html
```

Right-click and select **Open with Live Server**.

The frontend will normally open at:

```text
http://127.0.0.1:5500/frontend/index.html
```

Keep the FastAPI backend running while using the frontend.

---

## 🔗 API Endpoints

### User APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/users/register` | Register a new user |
| POST | `/users/login` | Authenticate user |
| GET | `/users/me` | Retrieve logged-in user profile |

### Station APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/stations/` | Create a station |
| GET | `/stations/` | Retrieve all stations |

### Train APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/trains/` | Create a train |
| GET | `/trains/` | Retrieve all trains |
| GET | `/trains/{train_number}` | Retrieve a train by number |

### Schedule and Seat APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/schedules/` | Create a train schedule |
| GET | `/schedules/{schedule_id}/seats` | Retrieve schedule seats |
| GET | `/schedules/{schedule_id}/availability` | Retrieve seat availability |
| GET | `/schedules/search` | Search trains |

### Booking APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/bookings/` | Create a booking |
| GET | `/bookings/my-bookings` | Retrieve user bookings |
| GET | `/bookings/{booking_reference}` | Retrieve booking details |
| POST | `/bookings/{booking_reference}/cancel` | Cancel a booking |

---

## 🔒 Concurrency Handling

One of the important features of this project is preventing multiple users from successfully booking the same seat.

The booking service uses SQLAlchemy's `with_for_update()` to lock selected seat rows during booking.

### Booking Process

1. Receive the selected seat IDs.
2. Lock the corresponding seat rows in the database.
3. Check whether the selected seats are available.
4. Validate that the seats belong to the selected schedule and quota.
5. Create the booking and passenger records.
6. Update the seat status to `BOOKED`.
7. Commit the transaction.

If another request attempts to book an already-booked seat, the API rejects it with:

```json
{
  "detail": "Seat S001 is no longer available"
}
```

HTTP response:

```text
409 Conflict
```

The concurrency behavior was manually tested with simultaneous booking requests against the local PostgreSQL-backed application. The expected behavior was one successful booking and a conflict response for the competing request.

Booking creation and seat updates are handled within a transaction to avoid partially completed bookings.

---

## 🧪 Testing

The backend includes an automated test suite built using **Pytest and FastAPI TestClient**.

### Automated Backend Testing

The test suite contains **59 test cases** covering:

- User registration and authentication.
- JWT token validation.
- Station creation and retrieval.
- Train creation and retrieval.
- Schedule creation and validation.
- Past-date and invalid-date search validation.
- Train search and seat availability.
- Successful and failed bookings.
- Duplicate seat booking prevention.
- Booking quota validation.
- Passenger data validation.
- Multiple passenger bookings.
- Booking history and ownership.
- Booking cancellation and seat release.
- Unauthorized access and invalid booking references.

### Test Environment

The automated tests use an isolated SQLite database, keeping test data separate from the main PostgreSQL database.

The test configuration is maintained in `backend/tests/conftest.py`, and pytest settings are maintained in `backend/pytest.ini`.

### Running Automated Tests

Navigate to the backend directory:

```powershell
cd backend
```

Install development dependencies:

```powershell
python -m pip install -r requirements-dev.txt
```

Run the complete test suite:

```powershell
python -m pytest -v
```

The latest verified local test run completed with:

```text
59 passed
```

### Manual Testing

Swagger UI and browser-based testing were also used to verify:

- User registration and login.
- JWT authentication and profile retrieval.
- Station and train APIs.
- Train search and seat selection.
- Passenger information submission.
- Booking confirmation and history.
- Ticket cancellation.
- Seat availability after cancellation.
- Frontend validation and error handling.
- Responsive frontend behavior.
- Concurrent booking attempts for the same seat.

Backend APIs were tested using Swagger UI at `/docs`, while frontend functionality was tested through VS Code Live Server.

---

## 🚀 Future Improvements

- Payment gateway integration.
- Booking confirmation notifications.
- Email notifications.
- Improved seat selection interface.
- Advanced train filtering and sorting.
- Expand automated frontend testing.
- Deployment to a cloud platform.

---

## ⚠️ Project Scope

This is an academic and portfolio project that simulates railway ticket booking.

It stores bookings in its own PostgreSQL database. It is not connected to the official Indian Railways reservation system and does not issue official railway tickets, PNRs or process real payments.

---

## 👩‍💻 Author

Developed as a full-stack project to demonstrate REST API development, database management, authentication, frontend integration, automated testing and concurrency-aware booking logic.

**GitHub Repository:**

https://github.com/sameekshashetty11/tatkal-booking
## 🌐 Live Deployment

- Frontend: https://tatkal-booking-frontend.vercel.app
- Backend: https://tatkal-booking-production.up.railway.app
- API Documentation: https://tatkal-booking-production.up.railway.app/docs

### Deployment Architecture

- Frontend: Vercel
- Backend: Railway (FastAPI)
- Database: Neon PostgreSQL

### Production Environment Variables

- DATABASE_URL
- SECRET_KEY
- FRONTEND_URL