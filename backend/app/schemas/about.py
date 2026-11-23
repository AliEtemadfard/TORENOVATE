"""Plain fields for the existing About PageContent record."""

from pydantic import BaseModel, ConfigDict, Field


class AboutFields(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    headline: str = Field("About TORENOVATE", max_length=300, title="Main Heading")
    intro: str = Field(
        "Learn about our approach to residential renovation.",
        max_length=4000,
        title="Introductory Description",
    )
    hero_label: str = Field("About TORENOVATE", max_length=160, title="Introductory Label")
    story_label: str = Field("Company background", max_length=160, title="Background Section Label")
    story_title: str = Field("Our company", max_length=300, title="Company Story Heading")
    story_text: str = Field(
        "",
        max_length=8000,
        title="Company Background and Story",
        description="Enter approved company history. Leave empty to hide this section.",
    )
    positioning_title: str = Field("Our approach", max_length=300, title="Positioning Heading")
    positioning_text: str = Field("", max_length=6000, title="Positioning Statement")
    mission_title: str = Field("Our mission", max_length=300, title="Mission Heading")
    mission_text: str = Field(
        "",
        max_length=6000,
        title="Mission Statement",
        description="Optional. Add your approved mission; no statement is invented automatically.",
    )
    values_label: str = Field("Working approach", max_length=160, title="Values Section Label")
    values_title: str = Field("Our values", max_length=300, title="Values Section Heading")
    value_1_title: str = Field("", max_length=200, title="First Value Heading")
    value_1_text: str = Field("", max_length=2000, title="First Value Description")
    value_2_title: str = Field("", max_length=200, title="Second Value Heading")
    value_2_text: str = Field("", max_length=2000, title="Second Value Description")
    value_3_title: str = Field("", max_length=200, title="Third Value Heading")
    value_3_text: str = Field("", max_length=2000, title="Third Value Description")
    credibility_title: str = Field(
        "Professional background & credibility",
        max_length=300,
        title="Professional Background Heading",
    )
    credibility_text: str = Field(
        "",
        max_length=6000,
        title="Professional Background Description",
        description="Publish verified information only. Existing approved cards are preserved.",
    )
    reviews_title: str = Field(
        "Reviews & recognition",
        max_length=300,
        title="Shared Reviews Section Heading",
        description="Reviews, order, approval, profile links, and awards come from Homepage.",
    )
    warranty_title: str = Field("Warranty & support", max_length=300, title="Warranty Heading")
    warranty_text: str = Field(
        "",
        max_length=4000,
        title="Warranty and Support Description",
        description="Optional. Only enter approved terms; leave empty to hide this panel.",
    )
    projects_title: str = Field(
        "Selected project examples", max_length=300, title="Featured Projects Heading"
    )
    projects_empty_title: str = Field(
        "Project portfolio in preparation",
        max_length=300,
        title="Heading When No Featured Projects Are Available",
    )
    projects_empty_text: str = Field(
        "Published featured projects appear here when available.",
        max_length=2000,
        title="Description When No Featured Projects Are Available",
    )
    projects_link_text: str = Field(
        "View all project examples", max_length=160, title="Portfolio Link Text"
    )
    cta_title: str = Field("Discuss your renovation", max_length=300, title="Closing Heading")
    cta_text: str = Field(
        "Tell us what you are planning for your home.", max_length=2000, title="Closing Description"
    )
    cta_label: str = Field("Request a Quote", max_length=160, title="Contact Button Text")
    seo_title: str = Field("", max_length=250, title="Custom Search Title (optional)")
    seo_description: str = Field("", max_length=2000, title="Custom Search Description (optional)")
