"""Authentication dependencies shared by the routers."""
from __future__ import annotations

from datetime import datetime

from fastapi import Depends, Request, Response
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import MemberSession, TeacherSession
from app.services import auth


def now(request: Request) -> datetime:
    return request.app.state.clock()


def source_of(request: Request) -> str:
    # Taken from the connection, never from a client-supplied forwarding header.
    return request.client.host if request.client else "unknown"


def require_teacher(request: Request, db: Session = Depends(get_db)) -> TeacherSession:
    return auth.current_teacher(db, request.cookies.get(auth.TEACHER_COOKIE), now(request))


def require_member(request: Request, db: Session = Depends(get_db)) -> MemberSession:
    return auth.current_member(db, request.cookies.get(auth.MEMBER_COOKIE), now(request))


def set_session_cookie(response: Response, request: Request, name: str, token: str) -> None:
    response.set_cookie(
        name,
        token,
        max_age=int(auth.SESSION_ABSOLUTE.total_seconds()),
        httponly=True,
        samesite="strict",
        secure=request.app.state.settings.cookie_secure,
        path="/",
    )
