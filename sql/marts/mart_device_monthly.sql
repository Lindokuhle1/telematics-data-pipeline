SELECT
  device_id,
  event_month,
  COUNT(*) AS samples,
  ROUND(AVG(speed_kph), 3) AS avg_speed_kph,
  ROUND(MAX(speed_kph), 3) AS peak_speed_kph,
  ROUND(AVG(temperature_c), 3) AS avg_temperature_c,
  SUM(harsh_brake_flag) AS harsh_brakes,
  SUM(idle_flag) AS idle_events,
  COUNT(DISTINCT trip_id) AS trips
FROM stg_telematics
GROUP BY device_id, event_month
ORDER BY device_id, event_month;
