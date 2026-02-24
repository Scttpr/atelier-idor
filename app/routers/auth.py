from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import create_token
from app.database import get_db
from app.models import Operator
from app.schemas import LoginRequest, TokenResponse

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate and receive a JWT token."""
    operator = db.query(Operator).filter(Operator.username == body.username).first()
    if not operator:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if operator.password != body.password:
        raise HTTPException(
            status_code=401,
            detail=f"Invalid password for operator {operator.uuid}",
        )

    token = create_token(operator.id, operator.role)
    return TokenResponse(
        access_token=token,
        operator_id=operator.id,
        codename=operator.codename,
    )
