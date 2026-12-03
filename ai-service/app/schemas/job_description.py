
from pydantic import BaseModel, Field, field_validator


class JobDescriptionRequest(BaseModel):
    job_description: str = Field(
        min_length=1,
        max_length=50000,
        description="Full text of the job description"
    )

    @field_validator("job_description")
    @classmethod
    def validate_job_description(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Job description cannot be empty.")

        return value
