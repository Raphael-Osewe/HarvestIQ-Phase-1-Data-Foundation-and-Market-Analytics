-- BLOCKED: requires validated Erode benchmark modal prices by purchase month,
-- and FIFO purchase-to-sale allocation by product classification.
-- BRD holding cost: 90 per Qtl per month.
-- BRD polishing cost: 150 per Qtl once.
-- No holding gain is calculated until the required inputs and allocations
-- are available and validated.
SELECT
    'BLOCKED' AS status,
    90 AS holding_cost_per_qtl_per_month,
    150 AS polishing_cost_per_qtl_once,
    'Erode benchmark prices and FIFO allocations required' AS reason;
