CREATE TABLE council_meetings (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    docket text UNIQUE NOT NULL,
    caption text NOT NULL,
    layout text NOT NULL,
    starts_at timestamptz NOT NULL
);
CREATE TABLE seat_assignments (
    meeting_id integer NOT NULL REFERENCES council_meetings(id),
    seat text NOT NULL,
    label text NOT NULL,
    nominal_channel text NOT NULL,
    PRIMARY KEY (meeting_id, seat),
    UNIQUE (meeting_id, nominal_channel)
);
CREATE TABLE minute_clips (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    meeting_id integer NOT NULL REFERENCES council_meetings(id),
    turn_no integer NOT NULL CHECK (turn_no > 0),
    start_ms integer NOT NULL CHECK (start_ms >= 0),
    end_ms integer NOT NULL CHECK (end_ms > start_ms),
    section text NOT NULL,
    observed_channel text NOT NULL,
    console_zone text NOT NULL,
    draft_seat text NOT NULL,
    FOREIGN KEY (meeting_id, draft_seat) REFERENCES seat_assignments(meeting_id, seat),
    UNIQUE (meeting_id, turn_no),
    UNIQUE (id, meeting_id)
);
