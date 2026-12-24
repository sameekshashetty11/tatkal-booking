
# 🚆 Tatkal Ticket Booking System

A full-stack railway ticket booking application built using FastAPI, PostgreSQL, HTML, CSS, Bootstrap and JavaScript.

The system allows users to search trains, view seat availability, select seats, book tickets, view booking history and cancel bookings.

A key feature is concurrency-aware seat allocation to prevent multiple users from successfully booking the same seat.

---

## 📌 Project Overview

The Tatkal Ticket Booking System is designed to simulate an online railway reservation platform.

Users can register, log in, search for trains based on their journey details, select available seats and book tickets. The application also provides booking history and cancellation functionality.

The backend uses PostgreSQL for persistent storage and FastAPI for REST API development.

## 📸 Application Screenshots

### Homepage
![Homepage](screenshots/homepage.png)

### Train Search
![Train Search](screenshots/train-search.png)

### Seat Selection
![Seat Selection](screenshots/seat-selection.png)

### Booking History
![Booking History](screenshots/booking-history.png)

## ✨ Features

### User Authentication
- User registration and login.
- Password hashing.
- JWT-based authentication.
- Retrieve logged-in user profile.
- Logout functionality.

### Train Management
- Add and view railway stations.
- Add and view trains.
- Search trains by source, destination and journey date.
- Search using station name, station code or city.

### Seat Management
- Generate seat inventory for each train schedule.
- Separate Tatkal and General quotas.
- Display available and booked seats.
- View seat availability by schedule.

### Ticket Booking
- Select one or more available seats.
- Enter passenger details.
- Generate a unique booking reference.
- Prevent duplicate seat booking using database row locking.
- Store booking and passenger information in PostgreSQL.

### Booking Management
- View personal booking history.
- Retrieve booking details using booking reference.
- Cancel confirmed bookings.
- Release seats after cancellation.
- Preserve cancelled booking records.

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
| Development Tools | VS Code, pgAdmin, Git |

---

## 🏗️ Project Architecture

The application follows a simple client-server architecture.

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
       -------------------
       |        |        |
       v        v        v
   Routes   Services   Security
       |        |        |
       -------------------
              |
              v
        SQLAlchemy ORM
              |
              v
        POSTGRESQL DB
```

---

## 📂 Project Structure

```text
tatkal-booking/
│
├── backend/
│   ├── app/
│   │   ├── core/
│   │   │   ├── dependencies.py
│   │   │   └── security.py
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
│   ├── .env.example
│   └── requirements.txt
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

### 1. Clone the repository

```bash
git clone https://github.com/sameekshashetty11/tatkal-booking.git
```

Navigate into the project:

```bash
cd tatkal-booking
```

### 2. Create the PostgreSQL database

Open pgAdmin and create a database named:

```text
tatkal_db
```

### 3. Set up the backend

Open the terminal inside the project folder:

```powershell
cd backend
```

Create a virtual environment:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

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

Never commit your actual `.env` file to GitHub.

### 5. Start the FastAPI backend

From the backend folder, run:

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

### 6. Start the frontend

Open the project in VS Code.

Navigate to:

```text
frontend/index.html
```

Right-click and select:

**Open with Live Server**

The frontend will open in your browser, normally at:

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
| GET | `/users/me` | Get logged-in user |

### Station APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/stations/` | Create station |
| GET | `/stations/` | Get all stations |

### Train APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/trains/` | Create train |
| GET | `/trains/` | Get all trains |
| GET | `/trains/{train_number}` | Get train by number |

### Schedule and Seat APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/schedules/` | Create train schedule |
| GET | `/schedules/{schedule_id}/seats` | Get schedule seats |
| GET | `/schedules/{schedule_id}/availability` | Get seat availability |
| GET | `/schedules/search` | Search trains |

### Booking APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/bookings/` | Create booking |
| GET | `/bookings/my-bookings` | View user bookings |
| GET | `/bookings/{booking_reference}` | Get booking details |
| POST | `/bookings/{booking_reference}/cancel` | Cancel booking |

---

## 🔒 Concurrency Handling

One of the important features of this project is preventing duplicate seat bookings.

The booking service uses SQLAlchemy's `with_for_update()` to lock selected seat rows during booking.

The booking process:

1. Receives the selected seat IDs.
2. Locks the corresponding database rows.
3. Checks whether the seats are available.
4. Creates the booking and passenger records.
5. Updates the seat status to `BOOKED`.
6. Commits the transaction.

If another request attempts to book a seat that is already booked, the API rejects it with:

```json
{
  "detail": "Seat S001 is no longer available"
}
```

HTTP response:

```text
409 Conflict
```

This was manually tested using two simultaneous booking requests. In each of two test trials, one request returned `201 Created` and the other returned `409 Conflict`.

---

## 🧪 Testing

The following functionality has been manually tested in the local development environment:

- User registration and login.
- JWT authentication and profile retrieval.
- Station and train creation.
- Train schedule creation.
- Seat inventory generation.
- Train search using station details and journey date.
- Seat availability checking.
- Passenger detail submission.
- Successful ticket booking.
- Booking history retrieval.
- Ticket cancellation.
- Seat release after cancellation.
- Duplicate cancellation rejection.
- Concurrent booking attempts for the same seat.

Swagger UI was used for backend API testing, while the frontend was tested through the browser using Live Server.

---

## 🚀 Future Improvements

- Payment gateway integration.
- Booking confirmation notifications.
- Email notifications.
- Improved seat selection interface.
- Advanced train filtering and sorting.
- Deployment to a cloud platform.
- Automated backend and frontend tests.

---

## ⚠️ Project Scope

This is an academic and portfolio project that simulates railway ticket booking.

It stores bookings in its own PostgreSQL database. It is not connected to the official Indian Railways reservation system and does not issue official railway tickets, PNRs or process real payments.

---

## 👩‍💻 Author

Developed as a full-stack project to demonstrate REST API development, database management, authentication, frontend integration and concurrency-aware booking logic.

**GitHub Repository:**

https://github.com/sameekshashetty11/tatkal-booking
```

## Step 2: Save and push README to GitHub

Save the file using `Ctrl + S`.

Open your VS Code terminal at the project root:

```powershell
git status
```

Then run:

```powershell
git add README.md
git commit -m "Add project documentation"
git push origin main
```

<text color="secondary" size="xs">The `.env` file must remain excluded from GitHub.</text>

## Step 3: Final project checklist

After the README is pushed, we'll do one final review.

<box border radius="lg" padding={3} gap={3}>
  **Tatkal Booking System — Final milestones**
  <row align="center" justify="between">
    Backend and database

    <badge color="success">Done</badge>
  </row>
  <row align="center" justify="between">
    Authentication

    <badge color="success">Done</badge>
  </row>
  <row align="center" justify="between">
    Train search and seat selection

    <badge color="success">Done</badge>
  </row>
  <row align="center" justify="between">
    Booking and cancellation

    <badge color="success">Done</badge>
  </row>
  <row align="center" justify="between">
    Concurrency verification

    <badge color="success">Passed</badge>
  </row>
  <row align="center" justify="between">
    README documentation

    <badge color="info">In progress</badge>
  </row>
  <row align="center" justify="between">
    Final GitHub cleanup and demo

    <badge color="secondary">Upcoming</badge>
  </row>
</box>

