from fastapi import FastAPI

app = FastAPI(title="Tatkal Booking API")

@app.get("/")
def home():
    return {"message": "Tatkal booking API is running"}