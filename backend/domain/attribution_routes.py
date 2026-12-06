from fastapi import APIRouter, Depends

from domain.attribution import prediction, queue_prediction
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(prefix="/turns", tags=["元数据归属估计"])


@router.post("/{clip_id}/attribution", status_code=202)
def start(clip_id: int, actor=Depends(require("operator", "reviewer"))):
    with transaction() as conn:
        return queue_prediction(conn, clip_id)


@router.get("/{clip_id}/attribution")
def rank(clip_id: int, actor=Depends(require("operator", "reviewer"))):
    with transaction() as conn:
        return prediction(conn, clip_id)
