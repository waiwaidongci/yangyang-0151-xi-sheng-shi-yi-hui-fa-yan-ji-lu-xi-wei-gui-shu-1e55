"""Manage meeting seating maps and track console time ranges."""
from fastapi import HTTPException


def get_meeting(conn, meeting_id, lock=False):
    statement = "SELECT * FROM council_meetings WHERE id=%s"
    if lock:
        statement += " FOR UPDATE"
    row = conn.execute(statement, (meeting_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "找不到会议")
    return row


def ensure_working(conn, meeting_id):
    meeting = get_meeting(conn, meeting_id, lock=True)
    release = conn.execute("SELECT id FROM minute_releases WHERE meeting_id=%s", (meeting_id,)).fetchone()
    if release:
        raise HTTPException(409, "已发布纪要冻结该场会议")
    return meeting


def agenda(conn):
    return conn.execute(
        """SELECT id, docket, caption, layout, starts_at, EXISTS (
             SELECT 1 FROM minute_releases WHERE meeting_id=m.id
           ) AS released FROM council_meetings m ORDER BY starts_at, docket"""
    ).fetchall()


def seat_roster(conn, meeting_id):
    get_meeting(conn, meeting_id)
    return conn.execute(
        """SELECT seat, label, nominal_channel FROM seat_assignments
        WHERE meeting_id=%s ORDER BY seat""", (meeting_id,),
    ).fetchall()


def register_meeting(conn, form):
    meeting = conn.execute(
        """INSERT INTO council_meetings (docket,caption,layout,starts_at)
        VALUES (%s,%s,%s,%s) RETURNING *""",
        (form.docket, form.caption, form.layout, form.starts_at),
    ).fetchone()
    with conn.cursor() as cursor:
        cursor.executemany(
            """INSERT INTO seat_assignments (meeting_id,seat,label,nominal_channel)
            VALUES (%s,%s,%s,%s)""",
            [(meeting["id"], entry.seat, entry.label, entry.nominal_channel) for entry in form.seats],
        )
    return meeting
