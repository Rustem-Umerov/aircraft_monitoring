
CREATE TABLE IF NOT EXISTS countries (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    south DOUBLE PRECISION NOT NULL,
    north DOUBLE PRECISION NOT NULL,
    west DOUBLE PRECISION NOT NULL,
    east DOUBLE PRECISION NOT NULL,

    CHECK (latitude BETWEEN -90 AND 90),
    CHECK (longitude BETWEEN -180 AND 180),
    CHECK (south BETWEEN -90 AND 90),
    CHECK (north BETWEEN -90 AND 90),
    CHECK (west BETWEEN -180 AND 180),
    CHECK (east BETWEEN -180 AND 180),
    CHECK (south <= north)
);

CREATE TABLE IF NOT EXISTS aircrafts (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    icao24 VARCHAR(6) NOT NULL,
    callsign VARCHAR(20),
    origin_country VARCHAR(100),
    longitude DOUBLE PRECISION,
    latitude DOUBLE PRECISION,
    baro_altitude DOUBLE PRECISION,
    velocity DOUBLE PRECISION,
    true_track DOUBLE PRECISION,
    vertical_rate DOUBLE PRECISION,
    on_ground BOOLEAN,
    country_id INTEGER NOT NULL REFERENCES countries(id),

    UNIQUE (icao24, country_id),

    CHECK (longitude IS NULL OR longitude BETWEEN -180 AND 180),
    CHECK (latitude IS NULL OR latitude BETWEEN -90 AND 90)
);
