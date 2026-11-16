DROP TABLE IF EXISTS requests;
DROP TABLE IF EXISTS tenants;

CREATE TABLE tenants (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO tenants (id, name) VALUES
('acme',  'Acme Corp'),
('beta',  'Beta Labs'),
('gamma', 'Gamma Inc'),
('delta', 'Delta AI');

CREATE TABLE requests (
    id             SERIAL PRIMARY KEY,
    tenant_id      TEXT NOT NULL,
    model          TEXT NOT NULL,
    input_tokens   INT  NOT NULL,
    output_tokens  INT  NOT NULL,
    latency_ms     INT  NOT NULL,
    status         TEXT NOT NULL,
    created_at     TIMESTAMPTZ NOT NULL
);

INSERT INTO requests (tenant_id, model, input_tokens, output_tokens, latency_ms, status, created_at) VALUES
('acme',  'gpt-small', 120,  80,  450, 'ok',      '2026-10-01 09:05+05:30'),
('acme',  'gpt-large', 300, 500, 2100, 'ok',      '2026-10-01 09:40+05:30'),
('beta',  'gpt-small',  50,  20,  300, 'ok',      '2026-10-01 10:15+05:30'),
('acme',  'gpt-small',  90,   0, 5000, 'timeout', '2026-10-01 11:00+05:30'),
('gamma', 'gpt-large', 800, 900, 3200, 'ok',      '2026-10-02 08:30+05:30'),
('beta',  'gpt-large', 200, 350, 1800, 'ok',      '2026-10-02 09:10+05:30'),
('acme',  'gpt-small', 110,  60,  400, 'ok',      '2026-10-02 12:45+05:30'),
('gamma', 'gpt-small',  70,  40,  350, 'ok',      '2026-10-02 14:20+05:30'),
('beta',  'gpt-small',  60,   0, 5000, 'timeout', '2026-10-03 09:00+05:30'),
('acme',  'gpt-large', 400, 650, 2600, 'ok',      '2026-10-03 10:30+05:30'),
('gamma', 'gpt-large', 500, 700, 2900, 'ok',      '2026-10-03 16:05+05:30'),
('beta',  'gpt-small',  80,  50,  420, 'ok',      '2026-10-03 18:40+05:30');
