ALTER TABLE profiles ADD COLUMN revision bigint NOT NULL DEFAULT 0;
ALTER TABLE profiles ADD COLUMN generation bigint NOT NULL DEFAULT 0;
ALTER TABLE profiles ADD COLUMN writer bytea;
ALTER TABLE profiles ADD COLUMN lease_end timestamptz;
CREATE TABLE profile_history (
    profile uuid REFERENCES profiles(id) ON DELETE CASCADE,
    revision bigint NOT NULL,
    state jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (profile, revision)
);
CREATE TABLE rewards (
    profile uuid REFERENCES profiles(id) ON DELETE CASCADE,
    event uuid NOT NULL,
    credits integer NOT NULL CHECK (credits BETWEEN 0 AND 1000000),
    cores integer NOT NULL CHECK (cores BETWEEN 0 AND 1000),
    claimed boolean NOT NULL DEFAULT false,
    PRIMARY KEY (profile, event)
);
CREATE TABLE commands (
    profile uuid REFERENCES profiles(id) ON DELETE CASCADE,
    operation uuid NOT NULL,
    request jsonb NOT NULL,
    result jsonb NOT NULL,
    delta_credits bigint NOT NULL,
    delta_cores bigint NOT NULL,
    PRIMARY KEY (profile, operation)
);
