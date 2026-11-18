"""Student endpoints. The group always comes from the verified session, never from the request."""
from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.api.deps import now, require_member, set_session_cookie, source_of
from app.db import get_db
from app.errors import ApiError
from app.models import Group, MemberSession
from app.services import activity as activity_service
from app.services import auth, export, projection, submission

router = APIRouter()


class MemberJoin(BaseModel):
    model_config = ConfigDict(extra="forbid")
    activityCode: str
    groupId: str
    groupPassword: str


class AnswerIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    partId: str
    text: str


class SubmissionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    requestId: str = Field(min_length=1, max_length=128)
    mappingVersionId: uuid.UUID
    answers: list[AnswerIn]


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


@router.post("/activities/{activity_id}/questions/{question_id}/submissions")
def submit_answer(
    activity_id: uuid.UUID,
    question_id: uuid.UUID,
    body: SubmissionIn,
    request: Request,
    member: MemberSession = Depends(require_member),
    db: Session = Depends(get_db),
) -> JSONResponse:
    member_id = member.id
    db.rollback()  # the lock below must be the first thing this transaction waits for
    request.app.state.hooks.get("before_submission_lock", lambda: None)()
    status, receipt = submission.submit(
        db,
        member_id,
        activity_id,
        question_id,
        body.requestId,
        body.mappingVersionId,
        [answer.model_dump() for answer in body.answers],
        now(request),
    )
    return JSONResponse(receipt, status_code=status)


@router.get("/activities/{activity_id}/results")
def results(activity_id: uuid.UUID, request: Request, round: int | None = None, db: Session = Depends(get_db)) -> dict[str, Any]:
    """The owning teacher may read at any phase. Members may read only after the activity ended.

    Bonus BF-08: the teacher may pass ?round=N for an earlier round; members always get the current round."""
    clock = now(request)
    teacher_token = request.cookies.get(auth.TEACHER_COOKIE)
    if teacher_token:
        teacher = auth.current_teacher(db, teacher_token, clock)
        activity_service.owned_activity(db, activity_id, teacher.teacher_id)
        return export.teacher_results(request.app.state.engine, activity_id, round)
    member = auth.current_member(db, request.cookies.get(auth.MEMBER_COOKIE), clock)
    return export.member_results(request.app.state.engine, activity_id, member)
