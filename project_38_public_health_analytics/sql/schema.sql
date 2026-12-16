-- SQLite reference schema for synthetic aggregate programme indicators.
CREATE TABLE IF NOT EXISTS indicator_observation (
    month TEXT NOT NULL,
    region TEXT NOT NULL,
    facility_id TEXT NOT NULL,
    indicator TEXT NOT NULL,
    reported_value REAL NOT NULL CHECK(reported_value BETWEEN 0 AND 100),
    target_value REAL NOT NULL CHECK(target_value BETWEEN 0 AND 100),
    completeness_pct REAL NOT NULL CHECK(completeness_pct BETWEEN 0 AND 100),
    reporting_delay_days INTEGER NOT NULL CHECK(reporting_delay_days BETWEEN 0 AND 365),
    PRIMARY KEY(month, facility_id, indicator)
);
