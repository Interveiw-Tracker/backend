from typing import Annotated, ClassVar, Self

from pydantic import BaseModel, Field, model_validator

# The largest value a Numeric(6, 2) column can hold.
Lpa = Annotated[float, Field(ge=0, le=9999.99)]


class PartialUpdate(BaseModel):
    """A change to some fields of a record: only the fields sent are applied."""

    # Fields that may be sent as null to empty them.
    nullable: ClassVar[frozenset[str]] = frozenset()

    @model_validator(mode="after")
    def reject_null_for_required_fields(self) -> Self:
        emptied = [name for name in self.model_fields_set - self.nullable if getattr(self, name) is None]
        if emptied:
            raise ValueError(f"cannot be null: {', '.join(sorted(emptied))}")
        return self
