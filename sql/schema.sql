CREATE TABLE IF NOT EXISTS aggregated_transaction (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    year INTEGER,
    quarter TEXT,
    state TEXT,
    district TEXT,
    payment_category TEXT,
    instrument_type TEXT,
    count INTEGER,
    amount REAL
);
CREATE TABLE IF NOT EXISTS map_map (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    year INTEGER,
    quarter TEXT,
    state TEXT,
    district TEXT,
    total_amount REAL
);
CREATE TABLE IF NOT EXISTS top_map (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    year INTEGER,
    quarter TEXT,
    entity_type TEXT,
    name TEXT,
    total_amount REAL,
    rank INTEGER
);
