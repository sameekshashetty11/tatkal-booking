
// Tatkal Express - Frontend JavaScript

// Set minimum journey date to today
const journeyDate = document.getElementById("journeyDate");

const today = new Date();
const localToday = new Date(
    today.getTime() - today.getTimezoneOffset() * 60000
).toISOString().split("T")[0];

journeyDate.min = localToday;


// Swap source and destination
const swapBtn = document.getElementById("swapBtn");

swapBtn.addEventListener("click", function () {

    const source = document.getElementById("source");
    const destination = document.getElementById("destination");

    const temp = source.value;

    source.value = destination.value;
    destination.value = temp;

});


// Handle train search form

// ======================================
// SEARCH TRAINS USING FASTAPI
// ======================================

const searchForm = document.getElementById("searchForm");

searchForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const source = document.getElementById("source").value.trim();
    const destination = document.getElementById("destination").value.trim();
    const journeyDate = document.getElementById("journeyDate").value;
    const quota = document.getElementById("quota").value;

    const message = document.getElementById("searchMessage");
    const resultsSection = document.getElementById("searchResultsSection");
    const resultsContainer = document.getElementById("trainResults");
    const searchSummary = document.getElementById("searchSummary");

    // Validate source and destination
    if (source.toLowerCase() === destination.toLowerCase()) {
        message.textContent = "Source and destination cannot be the same.";
        message.style.color = "red";
        return;
    }

    // Display loading message
    message.textContent = "Searching for trains...";
    message.style.color = "#193d67";

    resultsSection.classList.remove("d-none");

    resultsContainer.innerHTML = "";
    searchSummary.textContent = "Fetching available trains...";

    try {

        // Prepare API query parameters
        const params = new URLSearchParams({
            source: source,
            destination: destination,
            journey_date: journeyDate,
            quota: quota
        });

        // Call FastAPI train search endpoint
        const response = await fetch(
            `${API_BASE_URL}/schedules/search?${params.toString()}`
        );

        const data = await readAPIResponse(response);

        message.textContent = "Train search completed!";
        message.style.color = "green";

        searchSummary.textContent =
            `${data.total_trains} train(s) found for ${data.journey_date}.`;

        // Check whether trains were found
        if (data.trains.length === 0) {

            resultsContainer.innerHTML = `
                <div class="col-12">
                    <div class="empty-state text-center">
                        <i class="bi bi-train-front"></i>
                        <h4>No trains found</h4>
                        <p>Try another route or journey date.</p>
                    </div>
                </div>
            `;

            return;
        }

        // Display each train
        resultsContainer.innerHTML = data.trains.map(train => {

            const availableSeats =
                train.available_for_selected_quota;

            const availabilityClass =
                availableSeats > 0 ? "text-success" : "text-danger";

            const availabilityText =
                availableSeats > 0
                    ? `${availableSeats} ${quota} seats available`
                    : `No ${quota} seats available`;

            return `
                <div class="col-lg-6">

                    <div class="train-result-card">

                        <div class="d-flex justify-content-between
                                    align-items-start mb-3">

                            <div>
                                <h5>${escapeHTML(train.train_name)}</h5>
                                <span class="train-number">
                                    ${escapeHTML(train.train_number)}
                                </span>
                            </div>

                            <span class="quota-badge">
                                ${escapeHTML(train.selected_quota)}
                            </span>

                        </div>


                        <div class="train-route">

                            <div>
                                <h4>${escapeHTML(train.departure_time.slice(0, 5))}</h4>
                                <p>${escapeHTML(train.source_station)}</p>
                                <span>${escapeHTML(train.source_station_code)}</span>
                            </div>

                            <div class="route-line">
                                <i class="bi bi-train-front-fill"></i>
                                <hr>
                            </div>

                            <div class="text-end">
                                <h4>${escapeHTML(train.arrival_time.slice(0, 5))}</h4>
                                <p>${escapeHTML(train.destination_station)}</p>
                                <span>${escapeHTML(train.destination_station_code)}</span>
                            </div>

                        </div>


                        <hr>

                        <div class="d-flex justify-content-between
                                    align-items-center flex-wrap gap-2">

                            <div>
                                <small class="text-muted">Journey Date</small>
                                <p class="mb-0">
                                    ${escapeHTML(train.journey_date)}
                                </p>
                            </div>

                            <div>
                                <small class="text-muted">Seat Availability</small>
                                <p class="mb-0 fw-bold ${availabilityClass}">
                                    ${availabilityText}
                                </p>
                            </div>

                        </div>
                        <button
                            type="button"
                            class="btn btn-primary w-100 mt-3 select-seats-btn"
                            data-schedule-id="${train.schedule_id}"
                            data-quota="${escapeHTML(train.selected_quota)}"
                            data-train-name="${escapeHTML(train.train_name)}"
                            ${availableSeats <= 0 ? "disabled" : ""}>
                            Select Seats
                        </button>
                    </div>

                </div>
            `;

        }).join("");

    } catch(error) {

        message.textContent = error.message;
        message.style.color = "red";

        searchSummary.textContent = "Unable to complete train search.";

        resultsContainer.innerHTML = `
            <div class="col-12">
                <div class="empty-state text-center">
                    <h4>Something went wrong</h4>
                    <p>${escapeHTML(error.message)}</p>
                </div>
            </div>
        `;

    }

});


// Escape dynamic API values before inserting them into HTML
function escapeHTML(value) {

    return String(value).replace(/[&<>"']/g, function(character) {

        const replacements = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        };

        return replacements[character];

    });

}


// ======================================
// TATKAL EXPRESS - AUTHENTICATION
// ======================================

const API_BASE_URL =
    window.location.hostname === "localhost" ||
    window.location.hostname === "127.0.0.1"
        ? "http://127.0.0.1:8000"
        : "https://tatkal-booking-production.up.railway.app";


// Display success or error messages
function showAuthMessage(elementId, message, type) {

    const messageElement = document.getElementById(elementId);

    messageElement.textContent = message;
    messageElement.className = `alert alert-${type}`;
}


// Hide authentication messages
function clearAuthMessage(elementId) {

    const messageElement = document.getElementById(elementId);

    messageElement.textContent = "";
    messageElement.className = "alert d-none";
}


// Read API response and handle errors
async function readAPIResponse(response) {

    let data;

    try {
        data = await response.json();
    } catch {
        data = {};
    }

    if (!response.ok) {
        throw new Error(
            data.detail || "Something went wrong. Please try again."
        );
    }

    return data;
}


// ======================================
// USER REGISTRATION
// ======================================

const registerForm = document.getElementById("registerForm");

registerForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    clearAuthMessage("registerMessage");

    const userData = {
        full_name: document.getElementById("registerName").value.trim(),
        email: document.getElementById("registerEmail").value.trim(),
        phone_number: document.getElementById("registerPhone").value.trim() || null,
        password: document.getElementById("registerPassword").value
    };

    try {

        const response = await fetch(
            `${API_BASE_URL}/users/register`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(userData)
            }
        );

        const data = await readAPIResponse(response);

        showAuthMessage(
            "registerMessage",
            `Registration successful! Welcome, ${data.full_name}. You can now log in.`,
            "success"
        );

        registerForm.reset();

    } catch(error) {

        showAuthMessage(
            "registerMessage",
            error.message,
            "danger"
        );

    }

});


// ======================================
// USER LOGIN
// ======================================

const loginForm = document.getElementById("loginForm");

loginForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    clearAuthMessage("loginMessage");

    const loginData = {
        email: document.getElementById("loginEmail").value.trim(),
        password: document.getElementById("loginPassword").value
    };

    try {

        // Step 1: Login and obtain JWT token
        const loginResponse = await fetch(
            `${API_BASE_URL}/users/login`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(loginData)
            }
        );

        const loginResult = await readAPIResponse(loginResponse);

        // Store token for this browser tab's session
        sessionStorage.setItem(
            "tatkalAccessToken",
            loginResult.access_token
        );


        // Step 2: Get logged-in user's profile
        const profileResponse = await fetch(
            `${API_BASE_URL}/users/me`,
            {
                method: "GET",

                headers: {
                    "Authorization": `Bearer ${loginResult.access_token}`
                }
            }
        );

        const user = await readAPIResponse(profileResponse);

        // Step 3: Update navbar
        updateUserMenu(user);

        showAuthMessage(
            "loginMessage",
            `Welcome back, ${user.full_name}!`,
            "success"
        );

        loginForm.reset();

        // Close login modal
        const loginModalElement =
            document.getElementById("loginModal");

        const loginModal =
            bootstrap.Modal.getOrCreateInstance(loginModalElement);

        loginModal.hide();

    } catch(error) {

        // Remove token if authentication/profile loading failed
        sessionStorage.removeItem("tatkalAccessToken");

        showAuthMessage(
            "loginMessage",
            error.message,
            "danger"
        );

    }

});


// ======================================
// UPDATE NAVBAR AFTER LOGIN
// ======================================

function updateUserMenu(user) {

    const authButtons = document.getElementById("authButtons");
    const userMenu = document.getElementById("userMenu");
    const welcomeUser = document.getElementById("welcomeUser");

    authButtons.classList.add("d-none");

    userMenu.classList.remove("d-none");
    userMenu.classList.add("d-flex");

    welcomeUser.textContent = `Hi, ${user.full_name}`;
}


// ======================================
// LOGOUT
// ======================================

document.getElementById("logoutBtn").addEventListener(
    "click",
    function() {

        sessionStorage.removeItem("tatkalAccessToken");

        const authButtons = document.getElementById("authButtons");
        const userMenu = document.getElementById("userMenu");

        userMenu.classList.add("d-none");
        userMenu.classList.remove("d-flex");

        authButtons.classList.remove("d-none");

        alert("You have logged out successfully.");

    }
);


// ======================================
// RESTORE LOGIN AFTER PAGE REFRESH
// ======================================

async function checkExistingLogin() {

    const token = sessionStorage.getItem("tatkalAccessToken");

    if (!token) {
        return;
    }

    try {

        const response = await fetch(
            `${API_BASE_URL}/users/me`,
            {
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        const user = await readAPIResponse(response);

        updateUserMenu(user);

    } catch(error) {

        sessionStorage.removeItem("tatkalAccessToken");

    }

}

checkExistingLogin();

// ======================================
// SEAT SELECTION
// ======================================

let currentScheduleId = null;
let currentQuota = null;
let currentSelectedSeatIds = [];


// Handle Select Seats button clicks
document.getElementById("trainResults").addEventListener(
    "click",
    async function(event) {

        const button = event.target.closest(".select-seats-btn");

        if (!button) {
            return;
        }

        const scheduleId = button.dataset.scheduleId;
        const quota = button.dataset.quota;
        const trainName = button.dataset.trainName;

        await loadSeats(scheduleId, quota, trainName);
    }
);


// Fetch seats from FastAPI
async function loadSeats(scheduleId, quota, trainName) {

    const section = document.getElementById("seatSelectionSection");
    const seatsGrid = document.getElementById("seatsGrid");

    currentScheduleId = scheduleId;
    currentQuota = quota;
    currentSelectedSeatIds = [];

    section.classList.remove("d-none");

    document.getElementById("selectedTrainName").textContent = trainName;

    document.getElementById("selectedQuotaText").textContent =
        `${quota} Quota | Schedule ID: ${scheduleId}`;

    seatsGrid.innerHTML = "<p>Loading seats...</p>";

    updateSelectedSeats();

    section.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });

    try {

        const response = await fetch(
            `${API_BASE_URL}/schedules/${scheduleId}/seats`
        );

        const seats = await readAPIResponse(response);

        const quotaSeats = seats.filter(
            seat => seat.quota_type === quota
        );

        if (quotaSeats.length === 0) {
            seatsGrid.innerHTML =
                "<p>No seats found for this quota.</p>";
            return;
        }

        seatsGrid.innerHTML = quotaSeats.map(seat => {

            const isAvailable = seat.status === "AVAILABLE";

            return `
                <button
                    type="button"
                    class="seat-button ${isAvailable ? "available" : "booked"}"
                    data-seat-id="${seat.id}"
                    data-seat-number="${escapeHTML(seat.seat_number)}"
                    ${isAvailable ? "" : "disabled"}
                    title="${isAvailable ? "Available" : "Booked"}">

                    ${escapeHTML(seat.seat_number)}

                </button>
            `;

        }).join("");

    } catch(error) {

        seatsGrid.innerHTML = `
            <p class="text-danger">
                Unable to load seats: ${escapeHTML(error.message)}
            </p>
        `;

    }
}


// Handle individual seat selection
document.getElementById("seatsGrid").addEventListener(
    "click",
    function(event) {

        const seatButton = event.target.closest(
            ".seat-button.available"
        );

        if (!seatButton) {
            return;
        }

        const seatId = Number(seatButton.dataset.seatId);

        if (currentSelectedSeatIds.includes(seatId)) {

            currentSelectedSeatIds =
                currentSelectedSeatIds.filter(id => id !== seatId);

            seatButton.classList.remove("selected");

        } else {

            currentSelectedSeatIds.push(seatId);

            seatButton.classList.add("selected");

        }

        updateSelectedSeats();

    }
);


// Update selected seats summary
function updateSelectedSeats() {

    const count = currentSelectedSeatIds.length;

    document.getElementById("selectedSeatCount").textContent = count;

    const selectedButtons = Array.from(
        document.querySelectorAll(
            "#seatsGrid .seat-button.selected"
        )
    );

    const selectedNumbers = selectedButtons.map(
        button => button.dataset.seatNumber
    );

    document.getElementById("selectedSeatsList").textContent =
        count > 0 ? selectedNumbers.join(", ") : "No seats selected";
    document.getElementById("continueBookingBtn").disabled =
    count === 0;

}

// ======================================
// CONTINUE TO PASSENGER DETAILS
// ======================================

const continueBookingBtn =
    document.getElementById("continueBookingBtn");

continueBookingBtn.addEventListener("click", async function() {

    if (currentSelectedSeatIds.length === 0) {
        alert("Please select at least one seat.");
        return;
    }

    // Login is required for booking
    const token = sessionStorage.getItem("tatkalAccessToken");

    if (!token) {

        alert("Please login before booking your tickets.");

        const loginModal = bootstrap.Modal.getOrCreateInstance(
            document.getElementById("loginModal")
        );

        loginModal.show();
        return;
    }

    // Verify that the token is still valid
    try {

        const response = await fetch(`${API_BASE_URL}/users/me`, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (!response.ok) {

            sessionStorage.removeItem("tatkalAccessToken");

            alert("Your session has expired. Please login again.");

            const loginModal = bootstrap.Modal.getOrCreateInstance(
                document.getElementById("loginModal")
            );

            loginModal.show();
            return;
        }

        // Generate passenger forms
        generatePassengerForms();

    } catch(error) {

        alert("Unable to verify your login. Please try again.");

    }

});


// ======================================
// GENERATE PASSENGER FORMS
// ======================================

function generatePassengerForms() {

    const container =
        document.getElementById("passengerFormsContainer");

    const passengerSection =
        document.getElementById("passengerDetailsSection");

    const passengerForm =
        document.getElementById("passengerForm");

    const bookingSuccess =
        document.getElementById("bookingSuccess");

    document.getElementById("bookingMessage").className =
        "alert d-none";

    bookingSuccess.classList.add("d-none");
    passengerForm.classList.remove("d-none");

    // Get selected seats from the seat grid
    const selectedButtons = Array.from(
        document.querySelectorAll(
            "#seatsGrid .seat-button.selected"
        )
    );

    container.innerHTML = selectedButtons.map((seat, index) => {

        const seatNumber = seat.dataset.seatNumber;
        const seatId = seat.dataset.seatId;

        return `
            <div class="passenger-card">

                <div class="d-flex justify-content-between
                            align-items-center mb-3">

                    <h5>Passenger ${index + 1}</h5>

                    <span class="passenger-seat-badge">
                        Seat ${escapeHTML(seatNumber)}
                    </span>

                </div>

                <input type="hidden"
                    class="passenger-seat-id"
                    value="${seatId}">

                <div class="mb-3">
                    <label class="form-label">
                        Passenger Name
                    </label>

                    <input type="text"
                        class="form-control passenger-name"
                        minlength="2"
                        maxlength="100"
                        placeholder="Enter passenger name"
                        required>
                </div>

                <div class="row">

                    <div class="col-md-6 mb-3">
                        <label class="form-label">Age</label>

                        <input type="number"
                            class="form-control passenger-age"
                            min="1"
                            max="120"
                            placeholder="Enter age"
                            required>
                    </div>

                    <div class="col-md-6 mb-3">
                        <label class="form-label">Gender</label>

                        <select class="form-select passenger-gender"
                            required>

                            <option value="">Select Gender</option>
                            <option value="MALE">Male</option>
                            <option value="FEMALE">Female</option>
                            <option value="OTHER">Other</option>

                        </select>
                    </div>

                </div>

            </div>
        `;

    }).join("");

    passengerSection.classList.remove("d-none");

    passengerSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });

}


// ======================================
// CONFIRM TICKET BOOKING
// ======================================

const passengerForm =
    document.getElementById("passengerForm");

passengerForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const token = sessionStorage.getItem("tatkalAccessToken");

    const message = document.getElementById("bookingMessage");
    const confirmButton =
        document.getElementById("confirmBookingBtn");

    message.className = "alert d-none";

    // Validate passenger fields
    if (!passengerForm.reportValidity()) {
        return;
    }

    // Collect passenger information
    const passengerCards = document.querySelectorAll(
        ".passenger-card"
    );

    const passengers = Array.from(passengerCards).map(card => {

        return {
            passenger_name: card.querySelector(
                ".passenger-name"
            ).value.trim(),

            age: Number(card.querySelector(
                ".passenger-age"
            ).value),

            gender: card.querySelector(
                ".passenger-gender"
            ).value,

            seat_id: Number(card.querySelector(
                ".passenger-seat-id"
            ).value)
        };

    });

    // Prepare booking request
const bookingData = {
    schedule_id: Number(currentScheduleId),
    quota_type: currentQuota,
    passengers: passengers
};

    try {

        confirmButton.disabled = true;
        confirmButton.textContent = "Booking your tickets...";

        const response = await fetch(
            `${API_BASE_URL}/bookings/`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                },

                body: JSON.stringify(bookingData)
            }
        );

        const data = await readAPIResponse(response);

        // Display booking success
        document.getElementById("bookingReference").textContent =
            data.booking_reference;

        document.getElementById("bookingSuccess")
            .classList.remove("d-none");

        passengerForm.classList.add("d-none");

        document.getElementById("bookingSuccess").scrollIntoView({
            behavior: "smooth",
            block: "center"
        });

        // Clear previous selection
        currentSelectedSeatIds = [];

        // Refresh seat inventory from database
        await loadSeats(
            currentScheduleId,
            currentQuota,
            document.getElementById("selectedTrainName").textContent
        );

        updateSelectedSeats();

    } catch(error) {

        message.textContent = error.message;
        message.className = "alert alert-danger mt-3";

    } finally {

        confirmButton.disabled = false;

        confirmButton.innerHTML =
            '<i class="bi bi-ticket-perforated me-2"></i>Confirm Booking';

    }

});

// ======================================
// MY BOOKINGS - FETCH BOOKING HISTORY
// ======================================

const myBookingsBtn =
    document.getElementById("myBookingsBtn");

const myBookingsSection =
    document.getElementById("myBookingsSection");

const myBookingsList =
    document.getElementById("myBookingsList");

const bookingsMessage =
    document.getElementById("bookingsMessage");


// Open booking history
myBookingsBtn.addEventListener("click", loadMyBookings);


// Fetch bookings from FastAPI
async function loadMyBookings() {

    const token = sessionStorage.getItem("tatkalAccessToken");

    if (!token) {
        alert("Please login to view your bookings.");
        return;
    }

    myBookingsSection.classList.remove("d-none");

    myBookingsSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });

    bookingsMessage.className = "alert d-none";
    myBookingsList.innerHTML = "<p>Loading your bookings...</p>";

    try {

        const response = await fetch(
            `${API_BASE_URL}/bookings/my-bookings`,
            {
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        const bookings = await readAPIResponse(response);

        if (bookings.length === 0) {

            myBookingsList.innerHTML = `
                <div class="booking-empty">
                    <i class="bi bi-ticket-perforated"></i>
                    <h4>No bookings found</h4>
                    <p>You haven't booked any tickets yet.</p>
                </div>
            `;

            return;
        }

        // Display booking cards
        myBookingsList.innerHTML = bookings.map(booking => {

            const passengersHTML = booking.passengers.map(p => `
                <div class="passenger-history">
                    <span>
                        ${escapeHTML(p.passenger_name)}
                    </span>
                    <small>
                        Seat ID: ${p.seat_id} |
                        Age: ${p.age} |
                        ${escapeHTML(p.gender)}
                    </small>
                </div>
            `).join("");

            const bookingDate = new Date(
                booking.created_at
            ).toLocaleString();

            const isConfirmed = booking.status === "CONFIRMED";

            const cancelButton = isConfirmed ? `
                <button type="button"
                    class="btn btn-outline-danger cancel-booking-btn"
                    data-booking-reference="${escapeHTML(booking.booking_reference)}">

                    <i class="bi bi-x-circle me-1"></i>
                    Cancel Ticket

                </button>
            ` : "";

            return `
                <div class="booking-history-card">

                    <div class="d-flex justify-content-between
                                align-items-center flex-wrap gap-2">

                        <div>
                            <h5>Booking Reference</h5>
                            <h4>
                                ${escapeHTML(booking.booking_reference)}
                            </h4>
                        </div>

                        <span class="booking-status
                            ${isConfirmed ? "confirmed-status" : "cancelled-status"}">

                            ${escapeHTML(booking.status)}

                        </span>

                    </div>

                    <hr>

                    <div class="booking-information">

                        <p>
                            <strong>Schedule ID:</strong>
                            ${booking.schedule_id}
                        </p>

                        <p>
                            <strong>Booking Date:</strong>
                            ${escapeHTML(bookingDate)}
                        </p>

                        <p>
                            <strong>Passengers:</strong>
                            ${booking.passengers.length}
                        </p>

                    </div>

                    <h6>Passenger Details</h6>

                    ${passengersHTML}

                    <div class="text-end mt-3">
                        ${cancelButton}
                    </div>

                </div>
            `;

        }).join("");

    } catch(error) {

        bookingsMessage.textContent = error.message;
        bookingsMessage.className = "alert alert-danger";

        myBookingsList.innerHTML = "";

    }

}


// ======================================
// CANCEL BOOKING
// ======================================

myBookingsList.addEventListener("click", async function(event) {

    const button = event.target.closest(".cancel-booking-btn");

    if (!button) {
        return;
    }

    const bookingReference = button.dataset.bookingReference;

    const confirmed = window.confirm(
        `Are you sure you want to cancel booking ${bookingReference}?`
    );

    if (!confirmed) {
        return;
    }

    const token = sessionStorage.getItem("tatkalAccessToken");

    button.disabled = true;
    button.textContent = "Cancelling...";

    try {

        const response = await fetch(
            `${API_BASE_URL}/bookings/${encodeURIComponent(bookingReference)}/cancel`,
            {
                method: "POST",

                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        const data = await readAPIResponse(response);

        bookingsMessage.textContent =
            `Booking ${data.booking_reference} cancelled successfully!`;

        bookingsMessage.className = "alert alert-success";

        // Refresh booking history
        await loadMyBookings();

        // Keep success message visible after refreshing
        bookingsMessage.textContent =
            `Booking ${data.booking_reference} cancelled successfully!`;

        bookingsMessage.className = "alert alert-success";

    } catch(error) {

        bookingsMessage.textContent = error.message;
        bookingsMessage.className = "alert alert-danger";

        button.disabled = false;
        button.textContent = "Cancel Ticket";

    }

});
