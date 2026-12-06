from fastapi import APIRouter, Depends

from domain.chamber import agenda, register_meeting, seat_roster
from domain.schemas import MeetingForm, TurnForm
from domain.turns import record_turn, turns_in
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(prefix="/meetings", tags=["会议与发言记录"])


@router.get("")
def list_meetings(actor=Depends(require())):
    with transaction() as conn:
        return agenda(conn)


@router.post("", status_code=201)
def new_meeting(form: MeetingForm, actor=Depends(require("operator"))):
    with transaction() as conn:
        return register_meeting(conn, form)


@router.get("/{meeting_id}/seats")
def seats(meeting_id: int, actor=Depends(require("operator", "reviewer"))):
    with transaction() as conn:
        return seat_roster(conn, meeting_id)


@router.get("/{meeting_id}/turns")
def list_turns(meeting_id: int, actor=Depends(require("operator", "reviewer"))):
    with transaction() as conn:
        return turns_in(conn, meeting_id)


@router.post("/{meeting_id}/turns", status_code=201)
def new_turn(meeting_id: int, form: TurnForm, actor=Depends(require("operator"))):
    with transaction() as conn:
        return record_turn(conn, meeting_id, form)
