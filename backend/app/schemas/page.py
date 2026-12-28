"""Validate the structured sections consumed by public page templates."""

import re

from pydantic import BaseModel, ConfigDict, Field, field_validator

PAGE_KEYS = {"services", "projects", "process", "contact", "privacy"}


class ProcessStage(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=300)
    summary: str = Field(default="", max_length=4000)
    detail: str = Field(default="", max_length=8000)


class ContactDetails(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    email: str = Field(default="", max_length=254)
    phone: str = Field(default="", max_length=80)
    address: str = Field(default="", max_length=1000)
    hours: str = Field(default="", max_length=1000)

    @field_validator("email")
    @classmethod
    def email_address(cls, value: str) -> str:
        if value and not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
            raise ValueError("Enter a valid contact email.")
        return value

    @field_validator("phone")
    @classmethod
    def phone_number(cls, value: str) -> str:
        if value and not re.fullmatch(r"[+\d\s().-]+", value):
            raise ValueError("Use a phone number with digits, spaces, +, (), dots or hyphens.")
        return value


def validate_page_sections(key: str, value: object) -> dict:
    if not isinstance(value, dict):
        raise ValueError("Structured sections must be a JSON object.")
    result = dict(value)
    if "process" in result:
        if (
            key != "process"
            or not isinstance(result["process"], list)
            or len(result["process"]) > 30
        ):
            raise ValueError("Manage up to 30 process stages on the process page only.")
        result["process"] = [
            ProcessStage.model_validate(item).model_dump() for item in result["process"]
        ]
    if "contact" in result:
        if key != "contact":
            raise ValueError("Manage shared contact details on the contact page only.")
        result["contact"] = ContactDetails.model_validate(result["contact"]).model_dump()
    for shared in ("warranty", "reviews", "profiles", "awards", "credibility", "workingApproach"):
        if shared in result:
            raise ValueError(
                "Manage reviews/awards in Homepage and warranty/company background in "
                "About Page Management. Remove duplicate shared sections from this page."
            )
    return result
