DROP VIEW IF EXISTS stg_telematics;

CREATE VIEW stg_telematics AS
SELECT
  device_id,
  timestamp,
  DATE(timestamp) AS event_date,
  SUBSTR(timestamp, 1, 7) AS event_month,
  CAST(speed_kph AS REAL) AS speed_kph,
  CAST(temperature_c AS REAL) AS temperature_c,
  CAST(odometer_km AS REAL) AS odometer_km,
  CAST(harsh_brake_flag AS INTEGER) AS harsh_brake_flag,
  CAST(idle_flag AS INTEGER) AS idle_flag,
  trip_id
FROM telematics_cleaned_enriched;
