from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Operation = Literal["trim", "title", "lower", "upper", "date", "number"]


class Plan(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mapping: list[list[str]]
    rules: dict[str, list[Operation]] = Field(default_factory=dict)
    keys: list[str] = Field(default_factory=list)
    required: list[str] = Field(default_factory=list)
    drop_duplicates: bool = False
    drop_missing: bool = False
    keep: list[int] = Field(default_factory=list)


class Approval(BaseModel):
    model_config = ConfigDict(extra="forbid")
    confirm: Literal["apply"]
