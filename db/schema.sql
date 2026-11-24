DROP TABLE IF EXISTS gateway_requests;

CREATE TABLE gateway_requests (
   id         SERIAL PRIMARY KEY,
   tenant_id  TEXT NOT NULL,
   prompt     TEXT NOT NULL,
   tokens     INT NOT NULL,
   created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_gateway_requests_tenant_id ON gateway_requests (tenant_id);