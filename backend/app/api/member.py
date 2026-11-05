"""Student endpoints. The group always comes from the verified session, never from the request."""
from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.api.deps import now, require_member, set_session_cookie, source_of
from app.db import get_db
from app.errors import ApiError
from app.models import Group, MemberSession
from app.services import activity as activity_service
from app.services import auth, projection

router = APIRouter()


class MemberJoin(BaseModel):
    model_config = ConfigDict(extra="forbid")
    activityCode: str
    groupId: str
    groupPassword: str


@router.get("/join-options")
def join_options(activityCode: str, request: Request, db: Session = Depends(get_db)) -> dict[str, Any]:
    key = ("join-options", source_of(request))
    limiter = request.app.state.limiters.join_options
    limiter.check(key)
    limiter.record(key)
    return activity_service.join_options(db, activityCode)


@router.post("/member/session", status_code=201)
def join(body: MemberJoin, request: Request, response: Response, db: Session = Depends(get_db)) -> dict[str, str]:
    hooks = request.app.state.hooks
    token, member = auth.join_activity(
        db,
        body.activityCode,
        body.groupId,
        body.groupPassword,
        source_of(request),
        request.app.state.limiters,
        now(request),
        after_password_verified=hooks.get("after_password_verified", lambda: None),
    )
    set_session_cookie(response, request, auth.MEMBER_COOKIE, token)
    return {"activityId": str(member.activity_id), "groupId": str(member.group_id)}


@router.get("/member/session")
def member_session(member: MemberSession = Depends(require_member), db: Session = Depends(get_db)) -> dict[str, str]:
    group = db.get(Group, member.group_id)
    return {"activityId": str(member.activity_id), "groupId": str(member.group_id), "groupName": group.display_name}


@router.delete("/member/session", status_code=204)
def leave(
    request: Request, response: Response, member: MemberSession = Depends(require_member), db: Session = Depends(get_db)
) -> None:
    auth.revoke(db, db.merge(member), now(request))
    response.delete_cookie(auth.MEMBER_COOKIE, path="/")


@router.get("/activities/{activity_id}/self")
def self_snapshot(activity_id: uuid.UUID, request: Request, db: Session = Depends(get_db)) -> dict[str, Any]:
    member = auth.current_member(db, request.cookies.get(auth.MEMBER_COOKIE), now(request))
    if member.activity_id != activity_id:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到資源。")
    return projection.member_snapshot(request.app.state.engine, member.activity_id, member.group_id)
