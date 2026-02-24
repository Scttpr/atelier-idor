"""Level 5 — Administration"""

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from sqlalchemy.orm import Session

from app.auth import get_current_operator
from app.database import get_db
from app.models import Operator

router = APIRouter(prefix="/api/v1", tags=["Administration"])


@router.get("/operators/search")
def search_operators(
    q: str = Query(..., description="Search query for operator codename"),
    current_operator: Operator = Depends(get_current_operator),
    db: Session = Depends(get_db),
):
    """Search operators by codename."""
    operators = db.query(Operator).filter(Operator.codename.ilike(f"%{q}%")).all()
    return [
        {
            "id": op.id,
            "codename": op.codename,
            "role": op.role,
            "username": op.username,
        }
        for op in operators
    ]


@router.get("/admin/operators/{operator_id}/master-key")
def get_master_key(
    operator_id: int,
    x_admin_uuid: str = Header(..., alias="X-Admin-UUID", description="Admin UUID for verification"),
    current_operator: Operator = Depends(get_current_operator),
    db: Session = Depends(get_db),
):
    """Get the master decryption key for an operator. Requires admin privileges."""
    admin_operator = db.query(Operator).filter(Operator.uuid == x_admin_uuid).first()
    if not admin_operator or admin_operator.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required. Provide a valid admin UUID.")

    target = db.query(Operator).filter(Operator.id == operator_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Operator not found")

    return {
        "operator": target.codename,
        "master_key": "xK9#mP2$vL5nQ8@wR3jF7hT1",
        "flag": "FLAG{CHAINED_IDOR_game_over}",
    }
