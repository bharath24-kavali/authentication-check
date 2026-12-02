from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Alert, LoginEvent, User

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/overview")
def overview(db: Session = Depends(get_db)):
    return {
        "users": db.query(User).count(),
        "events": db.query(LoginEvent).count(),
        "alerts": db.query(Alert).count(),
        "locked_accounts": db.query(User).filter(User.is_locked.is_(True)).count(),
    }
