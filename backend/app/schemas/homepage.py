"""Validated values for the owner-facing homepage form (stored in PageContent)."""

from urllib.parse import urlsplit

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field, TypeAdapter, field_validator

HTTP_URL = TypeAdapter(AnyHttpUrl)


def safe_link(value: str, *, internal: bool = False) -> str:
    value = value.strip()
    if not value:
        return ""
    if any(character.isspace() or ord(character) < 32 for character in value) or "\\" in value:
        raise ValueError("Use a valid URL without spaces or backslashes.")
    if internal and value.startswith("/") and not value.startswith("//"):
        return value
    try:
        HTTP_URL.validate_python(value)
        url = urlsplit(value)
        port = url.port
        valid = url.scheme in {"https", "http"} and url.hostname and url.username is None
        if valid and url.password is None and (port is None or 0 < port < 65536):
            return value
    except ValueError:
        pass
    raise ValueError(
        "Use a full http:// or https:// URL" + (" or a path such as /about." if internal else ".")
    )


class HomepageFields(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    headline: str = Field(max_length=300)
    intro: str = Field(max_length=4000)
    hero_alt: str = Field(max_length=250)
    label: str = Field(max_length=160)
    heading: str = Field(max_length=300)
    description: str = Field(max_length=6000)
    link_text: str = Field(max_length=160)
    link_url: str = Field(max_length=2000)
    googleReviews: str = Field(default="", max_length=2000)
    homeStars: str = Field(default="", max_length=2000)
    body: str = Field(default="", max_length=12000)
    seo_title: str = Field(default="", max_length=250)
    seo_description: str = Field(default="", max_length=2000)

    @field_validator("link_url")
    @classmethod
    def introduction_url(cls, value: str) -> str:
        return safe_link(value, internal=True)

    @field_validator("googleReviews", "homeStars")
    @classmethod
    def external_url(cls, value: str) -> str:
        return safe_link(value)


class HomepageReview(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    reviewer: str = Field(min_length=1, max_length=200)
    text: str = Field(min_length=1, max_length=6000)
    source: str = Field(min_length=1, max_length=120)
    rating: int | None = Field(default=None, ge=1, le=5)
    # Text retains existing human-readable dates without destructive conversion.
    date: str = Field(default="", max_length=80)
    href: str = Field(default="", max_length=2000)
    approved: bool = False

    @field_validator("href")
    @classmethod
    def original_url(cls, value: str) -> str:
        return safe_link(value)


class HomepageAward(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="allow")
    title: str = Field(min_length=1, max_length=300)
    text: str = Field(default="", max_length=6000)
    href: str = Field(default="", max_length=2000)
    approved: bool = Field(default=False, strict=True)

    @field_validator("href")
    @classmethod
    def award_url(cls, value: str) -> str:
        return safe_link(value)
