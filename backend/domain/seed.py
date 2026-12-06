"""Seed two draft meetings and the archived attribution reference corpus."""
from domain.demo_console import history


def seed(conn):
    with conn.cursor() as cursor:
        cursor.executemany(
            """INSERT INTO desk_history
            (reference,recorded_session,layout,section,channel,zone,awarded_seat)
            VALUES (%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (reference) DO NOTHING""", history(),
        )
    conn.execute(
        """INSERT INTO council_meetings (docket,caption,layout,starts_at) VALUES
        ('SQ-2026-1129-A','石桥市议会街巷夜间照明议程','round','2026-11-29 09:00:00+08'),
        ('SQ-2026-1129-B','石桥市议会公交站名听证','bench','2026-11-29 14:00:00+08')
        ON CONFLICT (docket) DO NOTHING"""
    )
    conn.execute(
        """INSERT INTO seat_assignments (meeting_id,seat,label,nominal_channel)
        SELECT m.id, s.* FROM council_meetings m CROSS JOIN (VALUES
            ('A-01','席位甲','CH-01'), ('A-02','席位乙','CH-02'), ('A-03','席位丙','CH-03')
        ) s(seat,label,nominal_channel) WHERE m.docket IN ('SQ-2026-1129-A','SQ-2026-1129-B')
        ON CONFLICT (meeting_id,seat) DO NOTHING"""
    )
    conn.execute(
        """INSERT INTO minute_clips
        (meeting_id,turn_no,start_ms,end_ms,section,observed_channel,console_zone,draft_seat)
        SELECT id,17,749000,761200,CASE layout WHEN 'round' THEN 'motion' ELSE 'hearing' END,
          'CH-02','north','A-01' FROM council_meetings WHERE docket IN ('SQ-2026-1129-A','SQ-2026-1129-B')
        ON CONFLICT (meeting_id,turn_no) DO NOTHING"""
    )
