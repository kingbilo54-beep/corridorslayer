CREATE TABLE accounts (
    id uuid PRIMARY KEY,
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE identities (
    issuer text NOT NULL,
    subject text NOT NULL,
    account_id uuid NOT NULL UNIQUE REFERENCES accounts(id),
    PRIMARY KEY (issuer, subject)
);
CREATE TABLE sessions (
    digest bytea PRIMARY KEY CHECK (octet_length(digest) = 32),
    account_id uuid NOT NULL REFERENCES accounts(id),
    expires_at timestamptz NOT NULL
);
CREATE TABLE login_tickets (
    digest bytea PRIMARY KEY CHECK (octet_length(digest) = 32),
    subject text NOT NULL,
    expires_at timestamptz NOT NULL
);
CREATE TABLE profiles (
    account_id uuid NOT NULL REFERENCES accounts(id),
    slot smallint NOT NULL CHECK (slot BETWEEN 1 AND 3),
    id uuid NOT NULL UNIQUE,
    state jsonb NOT NULL CHECK (jsonb_typeof(state) = 'object'),
    PRIMARY KEY (account_id, slot)
);
CREATE TABLE local_backups (
    account_id uuid NOT NULL REFERENCES accounts(id),
    slot smallint NOT NULL CHECK (slot BETWEEN 1 AND 3),
    revision bigint NOT NULL CHECK (revision > 0),
    payload bytea NOT NULL CHECK (octet_length(payload) <= 8388608),
    digest bytea NOT NULL CHECK (octet_length(digest) = 32),
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (account_id, slot, revision)
);
