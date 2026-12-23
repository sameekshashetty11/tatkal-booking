from pydantic import BaseModel


class StationCreate(BaseModel):

    station_name: str

    station_code: str

    city: str

    state: str


class StationResponse(BaseModel):

    id: int

    station_name: str

    station_code: str

    city: str

    state: str

    class Config:
        from_attributes = True