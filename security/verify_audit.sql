
BEGIN TRANSACTION
ISOLATION LEVEL REPEATABLE READ
READ ONLY;

SET LOCAL TIME ZONE 'UTC';

WITH ordered_chain AS (

    SELECT

        c.*,

        COALESCE(
            LAG(c.record_hash) OVER (
                ORDER BY c.sequence
            ),
            repeat('0', 64)
        ) AS expected_previous,

        encode(
            sha256(
                convert_to(
                    to_jsonb(a)::text,
                    'UTF8'
                )
            ),
            'hex'
        ) AS expected_payload

    FROM public.cat_audit_chain c

    LEFT JOIN public.audit_auditlog a
        ON a.id = c.audit_id

),

checks AS (

    SELECT

        *,

        encode(
            sha256(
                convert_to(
                    previous_hash ||
                    payload_hash ||
                    audit_id::text,
                    'UTF8'
                )
            ),
            'hex'
        ) AS expected_record

    FROM ordered_chain

),

totals AS (

    SELECT

        (
            SELECT COUNT(*)
            FROM public.audit_auditlog
        ) AS audit_records,

        (
            SELECT COUNT(*)
            FROM public.cat_audit_chain
        ) AS chain_records,

        (
            SELECT COUNT(*)
            FROM checks

            WHERE

                previous_hash
                    IS DISTINCT FROM expected_previous

                OR payload_hash
                    IS DISTINCT FROM expected_payload

                OR record_hash
                    IS DISTINCT FROM expected_record

        ) AS invalid_records,

        (
            SELECT COUNT(*)

            FROM public.audit_auditlog a

            LEFT JOIN public.cat_audit_chain c
                ON c.audit_id = a.id

            WHERE c.audit_id IS NULL

        ) AS missing_records

)

SELECT

    audit_records,

    chain_records,

    invalid_records,

    missing_records,

    CASE

        WHEN audit_records = chain_records

            AND invalid_records = 0

            AND missing_records = 0

        THEN 'VALID'

        ELSE 'INTEGRITY ALERT'

    END AS integrity_status

FROM totals;


SELECT

    sequence,

    audit_id,

    record_hash AS latest_chain_hash

FROM public.cat_audit_chain

ORDER BY sequence DESC

LIMIT 1;

COMMIT;
