"""Level 2 — Campaign management & Operator profile"""

from fastapi import APIRouter, Body, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_operator
from app.database import get_db
from app.models import Campaign, Operator
from app.schemas import CampaignUpdate

router = APIRouter(prefix="/api/v1", tags=["Campaign Management & Profile"])


@router.put("/campaigns/{campaign_id}")
def update_campaign(
    campaign_id: int,
    body: CampaignUpdate,
    current_operator: Operator = Depends(get_current_operator),
    db: Session = Depends(get_db),
):
    """Update a campaign."""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    # No actual write — just pretend the update succeeded
    flag = ""
    if campaign.operator_id != current_operator.id:
        flag = "FLAG{IDOR_WRITE_not_just_read}"

    return {
        "id": campaign.id,
        "operator_id": campaign.operator_id,
        "name": body.name or campaign.name,
        "target_count": body.target_count if body.target_count is not None else campaign.target_count,
        "ransom_amount": body.ransom_amount if body.ransom_amount is not None else campaign.ransom_amount,
        "status": body.status or campaign.status,
        "message": "Campaign updated successfully",
        "flag": flag,
    }


# ---- Operator Upgrade: IDOR + Mass Assignment ----

PROTECTED_FIELDS = {"role", "balance", "id", "uuid", "password", "created_at"}


@router.patch("/operators/{operator_id}")
def update_operator_profile(
    operator_id: int,
    body: dict = Body(...),
    current_operator: Operator = Depends(get_current_operator),
    db: Session = Depends(get_db),
):
    """Update an operator profile."""
    target = db.query(Operator).filter(Operator.id == operator_id).first()
    if not target or target.role == "admin":
        raise HTTPException(status_code=404, detail="Operator not found")

    flag = ""
    updated_fields = {}

    for key, value in body.items():
        if not hasattr(Operator, key):
            continue
        if key in PROTECTED_FIELDS and target.id != current_operator.id:
            flag = "FLAG{MASS_assignment_breaks_boundaries}"
        updated_fields[key] = value

    result = {
        "id": target.id,
        "codename": updated_fields.get("codename", target.codename),
        "role": updated_fields.get("role", target.role),
        "balance": updated_fields.get("balance", target.balance),
        "message": "Profile updated",
    }

    if flag:
        result["flag"] = flag

    return result
