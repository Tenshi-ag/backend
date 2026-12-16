from pydantic import BaseModel, ConfigDict, Field, AwareDatetime, field_validator
from .database import Status


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Create(Input):
    name: str = Field(
        min_length=1,
        max_length=100,
        pattern=r"^\p{L}[\p{L}\p{M} .’'·-]*$",
        examples=["Juan Pérez"],
    )
    email: str = Field(
        max_length=254,
        pattern=r"^[a-z0-9_+%-]+(?:\.[a-z0-9_+%-]+)*@(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$",
        examples=["juan@example.com"],
    )

    @field_validator("name", "email", mode="before")
    @classmethod
    def normalize(cls, value, info):
        if isinstance(value, str):
            value = value.strip()
            if info.field_name == "email":
                value = value.lower()
                if len(value.partition("@")[0]) > 64:
                    raise ValueError("Email local part too long")
        return value


class Change(Input):
    status: Status


class CustomerView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    status: Status
    created_at: AwareDatetime
