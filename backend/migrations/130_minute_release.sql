CREATE TABLE minute_releases (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    meeting_id integer UNIQUE NOT NULL REFERENCES council_meetings(id),
    docket text NOT NULL,
    caption text NOT NULL,
    file_reference text UNIQUE NOT NULL,
    published_by integer NOT NULL REFERENCES app_users(id),
    published_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE official_turns (
    release_id integer NOT NULL REFERENCES minute_releases(id),
    turn_no integer NOT NULL,
    start_ms integer NOT NULL,
    end_ms integer NOT NULL,
    seat text NOT NULL,
    public_name text NOT NULL,
    corrected boolean NOT NULL,
    PRIMARY KEY (release_id, turn_no)
);
