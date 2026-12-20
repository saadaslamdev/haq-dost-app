"""The family profile. None always means "we do not know yet"."""
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Province = Literal["punjab", "sindh", "kp", "balochistan", "islamabad", "gb", "ajk"]
Education = Literal["none", "primary", "secondary", "higher_secondary", "undergraduate", "postgraduate"]
MemberId = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]{0,29}$")]


class _Profile(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=False)


class Household(_Profile):
    province: Province | None = None
    monthly_income: Annotated[int, Field(ge=0)] | None = None
    receives_bisp: bool | None = None
    owns_plot: bool | None = None
    plot_area: Literal["urban", "rural"] | None = None
    plot_marla: Annotated[float, Field(ge=0)] | None = None
    nser_registered: bool | None = None


class Member(_Profile):
    id: MemberId
    gender: Literal["male", "female", "other"] | None = None
    age: Annotated[int, Field(ge=0, le=120)] | None = None
    age_months: Annotated[int, Field(ge=0, le=23)] | None = None
    education_level: Education | None = None
    institution_type: Literal["public", "private"] | None = None
    self_finance: bool | None = None
    last_exam_percent: Annotated[float, Field(ge=0, le=100)] | None = None
    matric_year: Annotated[int, Field(ge=1950, le=2100)] | None = None
    household_head: bool | None = None
    orphan: bool | None = None
    destitute: bool | None = None
    disability: bool | None = None
    parent_disability: bool | None = None
    planning_marriage: bool | None = None
    pregnant_or_lactating: bool | None = None

    @model_validator(mode="after")
    def keep_baby_age_consistent(self):
        if self.age is None and self.age_months is not None:
            self.age = self.age_months // 12
        elif self.age is not None and self.age >= 2:
            self.age_months = None
        return self


class Family(_Profile):
    household: Household = Field(default_factory=Household)
    members: list[Member] = Field(default_factory=list)

    def member(self, member_id):
        return next((m for m in self.members if m.id == member_id), None)


HOUSEHOLD_FIELDS = tuple(Household.model_fields)
MEMBER_FIELDS = tuple(name for name in Member.model_fields if name != "id")
