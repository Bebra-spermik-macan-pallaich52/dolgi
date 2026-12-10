CREATE TABLE IF NOT EXISTS categories (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name varchar(120) NOT NULL,
    description text NOT NULL,
    parent_id integer REFERENCES categories(id)
);

CREATE TABLE IF NOT EXISTS administrators (
    id integer PRIMARY KEY CHECK (id = 1),
    username varchar(100) NOT NULL,
    password_hash text NOT NULL
);
