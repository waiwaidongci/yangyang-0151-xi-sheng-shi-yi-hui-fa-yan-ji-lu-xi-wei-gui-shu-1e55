from fastapi import APIRouter, Depends

from domain.minutes import publish, release_details
from domain.schemas import ReleaseForm
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(prefix="/meetings", tags=["正式纪要"])


@router.post("/{meeting_id}/release", status_code=201)
def issue(meeting_id: int, form: ReleaseForm, actor=Depends(require("reviewer"))):
    with transaction() as conn:
        return publish(conn, meeting_id, actor["id"], form)


@router.get("/{meeting_id}/release")
def public_copy(meeting_id: int, actor=Depends(require())):
    with transaction() as conn:
        return release_details(conn, meeting_id)
