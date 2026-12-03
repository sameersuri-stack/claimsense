from datetime import date
from enum import Enum
from pydantic import BaseModel, Field


class ClaimType(str, Enum):
    AUTO = "auto"
    HEALTH = "health"
    PROPERTY = "property"


class Claim(BaseModel):
    claim_id: str
    policy_number: str
    claimant_name: str
    claim_type: ClaimType
    incident_date: date
    report_date: date
    amount_claimed: float = Field(gt=0)
    description: str


class Decision(str, Enum):
    APPROVE = "approve"
    REJECT = "reject"
    ESCALATE = "escalate"


class ClaimDecision(BaseModel):
    claim_id: str
    decision: Decision
    confidence: float = Field(ge=0, le=1)
    reasoning: str
    policy_citations: list[str] = []
    fraud_flags: list[str] = []