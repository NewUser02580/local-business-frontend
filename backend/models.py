from pydantic import BaseModel, Field, validator
import re

PHONE_RE = re.compile(r'^\+?\d{10,15}$')

class ContactForm(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., min_length=10, max_length=18)
    message: str = Field(..., min_length=3, max_length=2000)
    csrf_token: str | None = None

    @validator('phone')
    def phone_must_be_digits(cls, v):
        if not PHONE_RE.match(v.strip()):
            raise ValueError('phone must be 10–15 digits, may start with +')
        return v.strip()

    @validator('name')
    def clean_name(cls, v):
        return v.strip()

    @validator('message')
    def clean_message(cls, v):
        return v.strip()
