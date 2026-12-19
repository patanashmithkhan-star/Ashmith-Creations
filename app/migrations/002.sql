ALTER TABLE rate_buckets ADD COLUMN expires_at BIGINT NOT NULL DEFAULT 0;
CREATE INDEX rate_expiry ON rate_buckets(expires_at);
CREATE INDEX marker_order ON markers(at);
