SELECT
    table_name
FROM information_schema.tables
WHERE table_schema = 'credit_risk_raw'
  AND table_type = 'BASE TABLE'
ORDER BY table_name;


SELECT
    table_name,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_schema = 'credit_risk_raw'
ORDER BY table_name, ordinal_position;