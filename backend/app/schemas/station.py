from pydantic import BaseModel, ConfigDict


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

    model_config = ConfigDict(from_attributes=True)