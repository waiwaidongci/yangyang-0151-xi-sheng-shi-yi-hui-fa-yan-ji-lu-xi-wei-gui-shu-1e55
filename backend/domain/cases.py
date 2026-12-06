"""Open and inspect adjudication only after review material is available."""
from fastapi import HTTPException

from domain.attribution import prediction
from domain.chamber import ensure_working
from domain.turns import turn


def get_case(conn, case_id, writable=False):
    row = conn.execute("SELECT * FROM correction_cases WHERE id=%s", (case_id,)).fetchone()
    if not row:
        raise HTTPException(404, "找不到席位复核单")
    if writable:
        ensure_working(conn, row["meeting_id"])
        row = conn.execute("SELECT * FROM correction_cases WHERE id=%s FOR UPDATE", (case_id,)).fetchone()
        if row["state"] != "open":
            raise HTTPException(409, "复核单已定案")
    return row


def open_case(conn, clip_id, actor_id, form):
    clip = turn(conn, clip_id, working=True)
    try:
        result = prediction(conn, clip_id)
    except HTTPException as exc:
        raise HTTPException(409, "先完成席位估计并取得候选名单") from exc
    if result["status"] != "completed":
        raise HTTPException(409, "先完成席位估计并取得候选名单")
    return conn.execute(
        """INSERT INTO correction_cases (clip_id,meeting_id,opened_by,reason)
        VALUES (%s,%s,%s,%s) RETURNING *""",
        (clip_id, clip["meeting_id"], actor_id, form.reason),
    ).fetchone()


def dossier(conn, case_id):
    case = get_case(conn, case_id)
    evidence = conn.execute(
        """SELECT id,source,reference,claims_seat,reporter_id FROM turn_evidence
        WHERE case_id=%s ORDER BY id""", (case_id,),
    ).fetchall()
    recusals = conn.execute(
        "SELECT reviewer_id,reason FROM panel_recusals WHERE case_id=%s ORDER BY reviewer_id", (case_id,)
    ).fetchall()
    return {**case, "evidence": evidence, "recusals": recusals}
