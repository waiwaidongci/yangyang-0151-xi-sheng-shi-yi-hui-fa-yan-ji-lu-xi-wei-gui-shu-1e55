"""Queue one metadata-only estimate per turn and retain its review trace."""
from fastapi import HTTPException

from domain.chamber import get_meeting, seat_roster
from domain.seat_model import estimate
from domain.turns import turn
from foundation.jobs import enqueue


def prediction(conn, clip_id):
    item = conn.execute(
        """SELECT a.job_id, w.status, w.result FROM attribution_predictions a
        JOIN worker_jobs w ON w.id=a.job_id WHERE a.clip_id=%s""",
        (clip_id,),
    ).fetchone()
    if item is None:
        raise HTTPException(404, "未启动该片段的席位估计")
    return item


def queue_prediction(conn, clip_id):
    turn(conn, clip_id, working=True)
    saved = conn.execute(
        """SELECT a.job_id, w.status FROM attribution_predictions a
        JOIN worker_jobs w ON w.id=a.job_id WHERE a.clip_id=%s""",
        (clip_id,),
    ).fetchone()
    if saved and saved["status"] != "failed":
        return {"job_id": str(saved["job_id"])}
    job_id = enqueue(conn, "seat_attribution", {"clip_id": clip_id})
    conn.execute(
        """INSERT INTO attribution_predictions (clip_id, job_id) VALUES (%s,%s)
        ON CONFLICT (clip_id) DO UPDATE SET job_id=excluded.job_id""",
        (clip_id, job_id),
    )
    return {"job_id": job_id}


def prediction_job(conn, payload):
    clip = turn(conn, payload["clip_id"])
    meeting = get_meeting(conn, clip["meeting_id"])
    active_seats = {entry["seat"] for entry in seat_roster(conn, meeting["id"])}
    history = conn.execute("SELECT * FROM desk_history ORDER BY reference").fetchall()
    result = estimate(
        history,
        {"layout": meeting["layout"], "section": clip["section"],
         "channel": clip["observed_channel"], "zone": clip["console_zone"]},
        active_seats,
    )
    return {"clip_id": clip["id"], "draft_seat": clip["draft_seat"], **result}
