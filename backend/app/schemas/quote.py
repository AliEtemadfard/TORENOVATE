import re

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.cms import PRIMARY_SERVICE_SLUGS

EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class QuoteRequestCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True, str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=5, max_length=254)
    phone: str = Field(default="", max_length=50)
    location: str = Field(default="", max_length=200)
    service_slug: str = Field(default="", alias="service", max_length=120)
    project_slug: str = Field(default="", alias="project", max_length=160)
    timing: str = Field(default="", max_length=80)
    description: str = Field(min_length=20, max_length=4000)
    budget: str = Field(default="", max_length=120)
    idempotency_key: str = Field(alias="idempotencyKey", min_length=16, max_length=80)
    website: str = Field(default="", max_length=200)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        normalized = value.lower()
        if not EMAIL_PATTERN.fullmatch(normalized):
            raise ValueError("Enter a valid email address")
        return normalized

    @field_validator("service_slug")
    @classmethod
    def validate_service(cls, value: str) -> str:
        if value and value not in PRIMARY_SERVICE_SLUGS:
            raise ValueError("Select a valid service")
        return value

    @field_validator("project_slug")
    @classmethod
    def validate_project_slug(cls, value: str) -> str:
        if value and not SLUG_PATTERN.fullmatch(value):
            raise ValueError("Invalid project reference")
        return value


class QuoteRequestAccepted(BaseModel):
    status: str = "received"
    request_id: int | None = Field(default=None, alias="requestId")

    model_config = ConfigDict(populate_by_name=True, serialize_by_alias=True)
