"""Freeze the adjudicated seat record independently of working data."""
from fastapi import HTTPException

from domain.chamber import ensure_working, get_meeting


def release_details(conn, meeting_id):
    get_meeting(conn, meeting_id)
    release = conn.execute(
        """SELECT id, docket, caption, file_reference, published_at
        FROM minute_releases WHERE meeting_id=%s""", (meeting_id,),
    ).fetchone()
    if release is None:
        raise HTTPException(404, "该场纪要尚未发布")
    lines = conn.execute(
        """SELECT turn_no,start_ms,end_ms,seat,public_name,corrected FROM official_turns
        WHERE release_id=%s ORDER BY turn_no""", (release["id"],),
    ).fetchall()
    return {**release, "turns": lines}


def publish(conn, meeting_id, actor_id, form):
    meeting = ensure_working(conn, meeting_id)
    items = conn.execute(
        """SELECT t.turn_no,t.start_ms,t.end_ms,t.draft_seat,c.state,c.selected_seat,
          s.label
        FROM minute_clips t LEFT JOIN correction_cases c ON c.clip_id=t.id
        LEFT JOIN seat_assignments s ON s.meeting_id=t.meeting_id AND s.seat=c.selected_seat
        WHERE t.meeting_id=%s ORDER BY t.turn_no""", (meeting_id,),
    ).fetchall()
    if not items:
        raise HTTPException(409, "该场尚未登记发言片段")
    blocked = [item["turn_no"] for item in items if item["state"] != "decided"]
    if blocked:
        raise HTTPException(409, {"reason": "undecided_turns", "turns": blocked})
    release = conn.execute(
        """INSERT INTO minute_releases (meeting_id,docket,caption,file_reference,published_by)
        VALUES (%s,%s,%s,%s,%s) RETURNING id""",
        (meeting_id, meeting["docket"], meeting["caption"], form.file_reference, actor_id),
    ).fetchone()
    with conn.cursor() as cursor:
        cursor.executemany(
            """INSERT INTO official_turns (release_id,turn_no,start_ms,end_ms,seat,public_name,corrected)
            VALUES (%s,%s,%s,%s,%s,%s,%s)""",
            [(release["id"], item["turn_no"], item["start_ms"], item["end_ms"],
              item["selected_seat"], item["label"], item["selected_seat"] != item["draft_seat"]) for item in items],
        )
    return release_details(conn, meeting_id)
