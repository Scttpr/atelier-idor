from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Operator

SECRET_KEY = "rwaas-ctf-super-secret-key-2024"
ALGORITHM = "HS256"

security = HTTPBearer()


def create_token(operator_id: int, role: str) -> str:
    payload = {"operator_id": operator_id, "role": role}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )


def get_current_operator(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> Operator:
    payload = decode_token(credentials.credentials)
    operator = db.query(Operator).filter(Operator.id == payload["operator_id"]).first()
    if not operator:
        raise HTTPException(status_code=404, detail="Operator not found")
    return operator
