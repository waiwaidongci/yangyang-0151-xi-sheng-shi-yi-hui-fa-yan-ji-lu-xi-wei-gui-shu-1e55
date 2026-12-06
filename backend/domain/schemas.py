"""Validated council console, desk-log, and records office inputs."""
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, Field, StringConstraints, model_validator

Key = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^[A-Z0-9][A-Z0-9-]{1,31}$")]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=160)]
Positive = Annotated[int, Field(gt=0)]
Layout = Literal["round", "bench"]
Section = Literal["motion", "hearing"]
Zone = Literal["north", "south"]
Source = Literal["console_log", "clerk_sheet", "chair_note"]


class Assignment(BaseModel):
    seat: Key
    label: Text
    nominal_channel: Key


class MeetingForm(BaseModel):
    docket: Key
    caption: Text
    layout: Layout
    starts_at: AwareDatetime
    seats: list[Assignment] = Field(min_length=2, max_length=32)


class TurnForm(BaseModel):
    turn_no: Positive
    start_ms: int = Field(ge=0)
    end_ms: Positive
    section: Section
    observed_channel: Key
    console_zone: Zone
    draft_seat: Key

    @model_validator(mode="after")
    def check_duration(self):
        if self.end_ms <= self.start_ms:
            raise ValueError("结束毫秒必须晚于开始毫秒")
        return self


class CaseForm(BaseModel):
    reason: Text


class EvidenceForm(BaseModel):
    source: Source
    reference: Key
    claims_seat: Key


class DecisionForm(BaseModel):
    evidence_id: Positive
    note: Text


class ReleaseForm(BaseModel):
    file_reference: Key
