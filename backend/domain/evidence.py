"""Collect source-independent assertions and apply panel conflict checks."""
from fastapi import HTTPException

from domain.cases import get_case


def attach_evidence(conn, case_id, actor_id, form):
    case = get_case(conn, case_id, writable=True)
    return conn.execute(
        """INSERT INTO turn_evidence
        (case_id,meeting_id,reporter_id,source,reference,claims_seat)
        VALUES (%s,%s,%s,%s,%s,%s) RETURNING *""",
        (case_id, case["meeting_id"], actor_id, form.source, form.reference, form.claims_seat),
    ).fetchone()


def recuse(conn, case_id, actor_id, form):
    get_case(conn, case_id, writable=True)
    return conn.execute(
        """INSERT INTO panel_recusals (case_id,reviewer_id,reason)
        VALUES (%s,%s,%s) RETURNING *""", (case_id, actor_id, form.reason),
    ).fetchone()


def issue_decision(conn, case_id, reviewer_id, form):
    case = get_case(conn, case_id, writable=True)
    if conn.execute(
        """SELECT 1 FROM panel_recusals WHERE case_id=%s AND reviewer_id=%s
        UNION ALL SELECT 1 FROM turn_evidence WHERE case_id=%s AND reporter_id=%s""",
        (case_id, reviewer_id, case_id, reviewer_id),
    ).fetchone() or case["opened_by"] == reviewer_id:
        raise HTTPException(409, "已回避或提交过该案材料，须换独立复核员")
    entries = conn.execute(
        "SELECT id, source, claims_seat FROM turn_evidence WHERE case_id=%s ORDER BY id",
        (case_id,),
    ).fetchall()
    if not {"console_log", "clerk_sheet"}.issubset({entry["source"] for entry in entries}):
        raise HTTPException(409, "缺少控制台流水或书记员席签，不能定案")
    selected = next((entry for entry in entries if entry["id"] == form.evidence_id), None)
    if selected is None:
        raise HTTPException(409, "裁定凭据必须来源于同一复核单")
    return conn.execute(
        """UPDATE correction_cases SET state='decided',selected_seat=%s,decision_note=%s,decided_by=%s,
          selected_evidence_id=%s
        WHERE id=%s RETURNING *""",
        (selected["claims_seat"], form.note, reviewer_id, selected["id"], case_id),
    ).fetchone()
