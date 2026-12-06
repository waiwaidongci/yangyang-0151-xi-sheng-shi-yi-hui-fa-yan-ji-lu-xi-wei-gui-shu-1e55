"""Enforce immutable sequence and seating references for captured turns."""
from fastapi import HTTPException

from domain.chamber import ensure_working, get_meeting


def turn(conn, clip_id, working=False):
    item = conn.execute("SELECT * FROM minute_clips WHERE id=%s", (clip_id,)).fetchone()
    if item is None:
        raise HTTPException(404, "找不到发言片段")
    if working:
        ensure_working(conn, item["meeting_id"])
    return item


def turns_in(conn, meeting_id):
    get_meeting(conn, meeting_id)
    return conn.execute(
        "SELECT * FROM minute_clips WHERE meeting_id=%s ORDER BY turn_no", (meeting_id,)
    ).fetchall()


def record_turn(conn, meeting_id, form):
    ensure_working(conn, meeting_id)
    return conn.execute(
        """INSERT INTO minute_clips
        (meeting_id,turn_no,start_ms,end_ms,section,observed_channel,console_zone,draft_seat)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING *""",
        (meeting_id, form.turn_no, form.start_ms, form.end_ms, form.section,
         form.observed_channel, form.console_zone, form.draft_seat),
    ).fetchone()
