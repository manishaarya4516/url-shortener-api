from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime

from app.models.url import URL
from app.models.user import User
from app.schemas.url import URLCreate, URLOut
from app.utils.helpers import generate_short_code
from app.config import settings


def create_short_url(db: Session, data: URLCreate, user: User) -> URLOut:
    # handle custom code conflict
    if data.custom_code:
        taken = db.query(URL).filter(
            (URL.short_code == data.custom_code) | (URL.custom_code == data.custom_code)
        ).first()
        if taken:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Custom code already in use"
            )

    # generate unique short code
    short_code = _get_unique_code(db)

    url = URL(
        original_url=data.original_url,
        short_code=short_code,
        custom_code=data.custom_code,
        user_id=user.id,
    )
    db.add(url)
    db.commit()
    db.refresh(url)

    return _to_out(url)


def get_user_urls(db: Session, user: User) -> list[URLOut]:
    urls = db.query(URL).filter(URL.user_id == user.id).order_by(URL.created_at.desc()).all()
    return [_to_out(u) for u in urls]


def delete_url(db: Session, url_id: int, user: User):
    url = db.query(URL).filter(URL.id == url_id, URL.user_id == user.id).first()
    if not url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")

    db.delete(url)
    db.commit()


def resolve_short_code(db: Session, code: str) -> str:
    # check custom_code first, then short_code
    url = db.query(URL).filter(
        (URL.custom_code == code) | (URL.short_code == code)
    ).first()

    if not url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Short URL not found")

    url.clicks += 1
    url.last_accessed_at = datetime.utcnow()
    db.commit()

    return url.original_url


# --- internal helpers ---

def _get_unique_code(db: Session, max_tries: int = 5) -> str:
    for _ in range(max_tries):
        code = generate_short_code()
        exists = db.query(URL).filter(URL.short_code == code).first()
        if not exists:
            return code
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Could not generate a unique code, try again"
    )


def _to_out(url: URL) -> URLOut:
    active_code = url.custom_code or url.short_code
    return URLOut(
        id=url.id,
        original_url=url.original_url,
        short_code=url.short_code,
        custom_code=url.custom_code,
        short_url=f"{settings.BASE_URL}/{active_code}",
        clicks=url.clicks,
        created_at=url.created_at,
        last_accessed_at=url.last_accessed_at,
    )
