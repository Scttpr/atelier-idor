"""Level 4 — Transfers & Payload management"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_operator
from app.database import get_db
from app.models import Operator, Payload
from app.schemas import TransferRequest, TransferResponse

router = APIRouter(prefix="/api/v1", tags=["Transfers & Payload Management"])


@router.post("/transfers", response_model=TransferResponse)
def create_transfer(
    body: TransferRequest,
    current_operator: Operator = Depends(get_current_operator),
    db: Session = Depends(get_db),
):
    """Transfer funds between operators."""
    sender = db.query(Operator).filter(Operator.id == body.from_operator).first()
    receiver = db.query(Operator).filter(Operator.id == body.to_operator).first()

    if not sender or not receiver or sender.role == "admin" or receiver.role == "admin":
        raise HTTPException(status_code=404, detail="Operator not found")
    if sender.id == receiver.id:
        raise HTTPException(status_code=400, detail="Cannot transfer to yourself")
    if sender.balance < body.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    # No actual balance modification — just pretend it worked
    flag = ""
    if body.from_operator != current_operator.id:
        flag = "FLAG{TRUST_the_token_not_the_body}"

    return TransferResponse(
        message=f"Transferred {body.amount} BTC from operator {sender.codename} to {receiver.codename}",
        flag=flag,
    )


# ---- Level 4b: Enumeration via status code side-channel ----


@router.delete("/payloads/{payload_id}")
def delete_payload(
    payload_id: int,
    current_operator: Operator = Depends(get_current_operator),
    db: Session = Depends(get_db),
):
    """Delete one of your payloads."""
    payload = db.query(Payload).filter(Payload.id == payload_id).first()
    if not payload:
        raise HTTPException(status_code=404, detail="Payload not found")
    if payload.operator_id != current_operator.id:
        raise HTTPException(status_code=403, detail="Forbidden: you don't own this payload")

    # No actual deletion
    return {"message": f"Payload '{payload.name}' deleted successfully"}
