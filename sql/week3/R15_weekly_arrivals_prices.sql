-- BLOCKED: validated public Erode daily arrivals and modal-price data
-- are not currently available in the project analytics dataset.
-- Required source fields: date, arrivals, modal price.
-- Do not fabricate or infer market values.
SELECT
    'BLOCKED' AS status,
    'Validated Erode daily arrivals and modal-price data required' AS reason;
