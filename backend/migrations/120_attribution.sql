CREATE TABLE desk_history (
    reference text PRIMARY KEY,
    recorded_session text NOT NULL,
    layout text NOT NULL,
    section text NOT NULL,
    channel text NOT NULL,
    zone text NOT NULL,
    awarded_seat text NOT NULL
);
CREATE TABLE attribution_predictions (
    clip_id integer PRIMARY KEY REFERENCES minute_clips(id),
    job_id uuid UNIQUE NOT NULL REFERENCES worker_jobs(id)
);
CREATE TABLE correction_cases (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    clip_id integer UNIQUE NOT NULL,
    meeting_id integer NOT NULL,
    opened_by integer NOT NULL REFERENCES app_users(id),
    reason text NOT NULL,
    state text NOT NULL DEFAULT 'open' CHECK (state IN ('open','decided')),
    selected_seat text,
    decision_note text,
    decided_by integer REFERENCES app_users(id),
    selected_evidence_id integer,
    FOREIGN KEY (clip_id, meeting_id) REFERENCES minute_clips(id, meeting_id),
    FOREIGN KEY (meeting_id, selected_seat) REFERENCES seat_assignments(meeting_id, seat),
    UNIQUE (id, meeting_id),
    CHECK ((state = 'open' AND selected_seat IS NULL AND decision_note IS NULL AND decided_by IS NULL AND selected_evidence_id IS NULL)
        OR (state = 'decided' AND selected_seat IS NOT NULL AND decision_note IS NOT NULL AND decided_by IS NOT NULL AND selected_evidence_id IS NOT NULL))
);
CREATE TABLE turn_evidence (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    case_id integer NOT NULL,
    meeting_id integer NOT NULL,
    reporter_id integer NOT NULL REFERENCES app_users(id),
    source text NOT NULL CHECK (source IN ('console_log','clerk_sheet','chair_note')),
    reference text NOT NULL,
    claims_seat text NOT NULL,
    FOREIGN KEY (case_id, meeting_id) REFERENCES correction_cases(id, meeting_id),
    FOREIGN KEY (meeting_id, claims_seat) REFERENCES seat_assignments(meeting_id, seat),
    UNIQUE (case_id, source),
    UNIQUE (case_id, reference),
    UNIQUE (case_id, id)
);
CREATE TABLE panel_recusals (
    case_id integer NOT NULL REFERENCES correction_cases(id),
    reviewer_id integer NOT NULL REFERENCES app_users(id),
    reason text NOT NULL,
    PRIMARY KEY (case_id, reviewer_id)
);

ALTER TABLE correction_cases ADD FOREIGN KEY (id, selected_evidence_id)
    REFERENCES turn_evidence(case_id, id);
