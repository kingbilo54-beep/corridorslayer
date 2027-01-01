CREATE TABLE duels (
    id uuid PRIMARY KEY,
    host uuid NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    opponent uuid NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    accepted boolean NOT NULL DEFAULT false,
    moves jsonb NOT NULL DEFAULT '{}',
    CHECK (host <> opponent)
);
CREATE TABLE guilds (
    id uuid PRIMARY KEY,
    name text NOT NULL UNIQUE,
    owner uuid NOT NULL REFERENCES accounts(id) ON DELETE CASCADE
);
CREATE TABLE guild_members (
    account uuid PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
    guild uuid NOT NULL REFERENCES guilds(id) ON DELETE CASCADE
);
CREATE TABLE guild_invites (
    guild uuid NOT NULL REFERENCES guilds(id) ON DELETE CASCADE,
    account uuid NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    PRIMARY KEY (guild,account)
);
CREATE TABLE contributions (
    guild uuid NOT NULL REFERENCES guilds(id) ON DELETE CASCADE,
    account uuid NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    profile uuid NOT NULL,
    event uuid NOT NULL,
    PRIMARY KEY (profile,event),
    FOREIGN KEY (profile,event) REFERENCES rewards(profile,event) ON DELETE CASCADE
);
CREATE TABLE beta_access (
    account uuid PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
    enabled boolean NOT NULL DEFAULT true
);
CREATE TABLE cosmetics (
    account uuid NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    receipt uuid NOT NULL UNIQUE,
    item text NOT NULL CHECK (item IN ('radio_cover','profile_frame')),
    PRIMARY KEY (account,item)
);
