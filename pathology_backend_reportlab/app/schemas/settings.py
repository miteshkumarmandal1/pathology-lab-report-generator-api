from pydantic import BaseModel, Field


class LabSettingsUpdate(BaseModel):
    lab_name: str = Field(min_length=2, max_length=160)
    tagline: str = ""
    address: str = ""
    phone: str = ""
    email: str = ""
    registration_number: str = ""
    logo_data_uri: str | None = None
    footer_note: str = ""
    signatory_name: str = ""
    signatory_qualification: str = ""
