from pydantic import BaseModel


# --- Auth ---
class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    operator_id: int
    codename: str


# --- Campaign ---
class CampaignOut(BaseModel):
    id: int
    operator_id: int
    name: str
    target_count: int
    ransom_amount: float
    status: str
    operator_notes: str

    model_config = {"from_attributes": True}


class CampaignUpdate(BaseModel):
    name: str | None = None
    target_count: int | None = None
    ransom_amount: float | None = None
    status: str | None = None


# --- Payload ---
class PayloadOut(BaseModel):
    id: int
    operator_id: int
    name: str
    malware_type: str
    encryption_algo: str
    data: str
    operator_notes: str

    model_config = {"from_attributes": True}


# --- Transfer (Level 4) ---
class TransferRequest(BaseModel):
    from_operator: int
    to_operator: int
    amount: float
    reason: str = ""


class TransferResponse(BaseModel):
    message: str
    flag: str = ""



# --- Operator profile ---
class OperatorProfile(BaseModel):
    id: int
    codename: str
    role: str
    uuid: str
    balance: float

    model_config = {"from_attributes": True}


