"""Level 1 — Campaigns"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_operator
from app.database import get_db
from app.models import Campaign, Operator
from app.schemas import CampaignOut

router = APIRouter(prefix="/api/v1", tags=["Campaigns"])


@router.get("/campaigns/mine", response_model=list[CampaignOut])
def list_my_campaigns(
    current_operator: Operator = Depends(get_current_operator),
    db: Session = Depends(get_db),
):
    """List your own campaigns."""
    campaigns = db.query(Campaign).filter(Campaign.operator_id == current_operator.id).all()
    return campaigns


@router.get("/campaigns/{campaign_id}", response_model=CampaignOut)
def get_campaign(
    campaign_id: int,
    current_operator: Operator = Depends(get_current_operator),
    db: Session = Depends(get_db),
):
    """Get a campaign by ID."""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign
