CREATE TABLE print_jobs (
    id      bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title   text NOT NULL,
    pages   int  NOT NULL CHECK (pages > 0),
    status  text NOT NULL DEFAULT 'queued'
            CHECK (status IN ('queued', 'printing', 'done', 'failed')),
    printer text
);

-- What happened to each job, in order. The primary key allows only one event
-- with a given seq for each job.
CREATE TABLE job_events (
    job_id bigint NOT NULL REFERENCES print_jobs (id),
    seq    int    NOT NULL,
    kind   text   NOT NULL,
    PRIMARY KEY (job_id, seq)
);
