"""Level 3 — Payloads & Operator profiles"""

import base64

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_operator
from app.database import get_db
from app.models import Operator, Payload
from app.schemas import PayloadOut, OperatorProfile

router = APIRouter(prefix="/api/v1", tags=["Payloads & Operators"])


@router.get("/payloads/mine")
def list_my_payloads(
    current_operator: Operator = Depends(get_current_operator),
    db: Session = Depends(get_db),
):
    """List your payloads with their export links."""
    payloads = db.query(Payload).filter(Payload.operator_id == current_operator.id).all()
    results = []
    for p in payloads:
        encoded_id = base64.b64encode(str(p.id).encode()).decode()
        results.append({
            "id": p.id,
            "name": p.name,
            "export_link": f"/api/v1/payloads/export/{encoded_id}",
        })
    return results


@router.get("/payloads/export/{encoded_id}", response_model=PayloadOut)
def export_payload(
    encoded_id: str,
    current_operator: Operator = Depends(get_current_operator),
    db: Session = Depends(get_db),
):
    """Export a payload by its encoded ID."""
    try:
        payload_id = int(base64.b64decode(encoded_id).decode())
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid encoded ID")

    payload = db.query(Payload).filter(Payload.id == payload_id).first()
    if not payload:
        raise HTTPException(status_code=404, detail="Payload not found")
    return payload


@router.get("/operators/me", response_model=OperatorProfile)
def get_my_profile(
    current_operator: Operator = Depends(get_current_operator),
):
    """Get your own operator profile, including your UUID."""
    return current_operator


@router.get("/operators/{operator_uuid}/profile")
def get_operator_by_uuid(
    operator_uuid: str,
    current_operator: Operator = Depends(get_current_operator),
    db: Session = Depends(get_db),
):
    """Get an operator profile by UUID."""
    operator = db.query(Operator).filter(Operator.uuid == operator_uuid).first()
    if not operator:
        raise HTTPException(status_code=404, detail="Operator not found")

    result = {
        "id": operator.id,
        "codename": operator.codename,
        "role": operator.role,
        "uuid": operator.uuid,
        "balance": operator.balance,
    }

    if operator.id != current_operator.id:
        result["flag"] = "FLAG{VERBOSE_errors_leak_secrets}"

    return result
