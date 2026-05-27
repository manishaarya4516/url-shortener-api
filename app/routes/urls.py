from fastapi import APIRouter, Depends, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.url import URLCreate, URLOut
from app.services.url_service import (
    create_short_url,
    get_user_urls,
    delete_url,
    resolve_short_code,
)

router = APIRouter(tags=["URLs"])


@router.post("/urls", response_model=URLOut, status_code=201)
def create_url(
    data: URLCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_short_url(db, data, current_user)


@router.get("/urls", response_model=List[URLOut])
def list_urls(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_user_urls(db, current_user)


@router.delete("/urls/{url_id}", status_code=204)
def remove_url(
    url_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    delete_url(db, url_id, current_user)


# this needs to be last — catch-all short code redirect
@router.get("/{short_code}")
def redirect_url(short_code: str, db: Session = Depends(get_db)):
    original_url = resolve_short_code(db, short_code)
    return RedirectResponse(url=original_url, status_code=302)
