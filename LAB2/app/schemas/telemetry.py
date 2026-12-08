
from pydantic import BaseModel, Field


class TerrariumTelemetry(BaseModel):
    """Данные, полученные от датчика террариума"""

    device_id: str = Field(
        ...,
        description="Идентификатор устройства"
    )

    temperature: float = Field(
        ...,
        ge=-50,
        le=100,
        description="Температура воздуха в градусах Цельсия"
    )

    humidity: float = Field(
        ...,
        ge=0,
        le=100,
        description="Влажность воздуха в процентах"
    )
