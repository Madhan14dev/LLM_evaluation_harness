from pydantic import BaseModel, ConfigDict


class Contract(BaseModel):
    """Base for every data contract: unknown fields are errors, values are immutable."""

    model_config = ConfigDict(extra="forbid", frozen=True)
