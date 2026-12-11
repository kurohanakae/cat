
BEGIN;

SET LOCAL TIME ZONE 'UTC';

LOCK TABLE public.audit_auditlog
IN ACCESS EXCLUSIVE MODE;


CREATE TABLE public.cat_audit_chain (

    sequence BIGINT
        GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    audit_id UUID NOT NULL UNIQUE
        REFERENCES public.audit_auditlog(id)
        ON DELETE RESTRICT,

    previous_hash VARCHAR(64) NOT NULL,

    payload_hash VARCHAR(64) NOT NULL,

    record_hash VARCHAR(64) NOT NULL UNIQUE

);


CREATE FUNCTION public.cat_audit_append(
    p_audit_id UUID,
    p_payload JSONB
)
RETURNS VOID
LANGUAGE plpgsql
SET search_path = pg_catalog
AS $$
DECLARE

    v_previous TEXT;
    v_payload TEXT;
    v_record TEXT;

BEGIN

    PERFORM pg_advisory_xact_lock(
        824016024
    );

    SELECT record_hash
    INTO v_previous

    FROM public.cat_audit_chain

    ORDER BY sequence DESC

    LIMIT 1;

    v_previous := COALESCE(
        v_previous,
        repeat('0', 64)
    );

    v_payload := encode(
        sha256(
            convert_to(
                p_payload::text,
                'UTF8'
            )
        ),
        'hex'
    );

    v_record := encode(
        sha256(
            convert_to(
                v_previous ||
                v_payload ||
                p_audit_id::text,
                'UTF8'
            )
        ),
        'hex'
    );

    INSERT INTO public.cat_audit_chain (

        audit_id,
        previous_hash,
        payload_hash,
        record_hash

    )
    VALUES (

        p_audit_id,
        v_previous,
        v_payload,
        v_record

    );

END;
$$;


-- Establish baseline for existing audit records.

DO $$
DECLARE

    item RECORD;

BEGIN

    FOR item IN

        SELECT *
        FROM public.audit_auditlog
        ORDER BY created_at, id

    LOOP

        PERFORM public.cat_audit_append(
            item.id,
            to_jsonb(item)
        );

    END LOOP;

END;
$$;


CREATE FUNCTION public.cat_audit_insert()
RETURNS TRIGGER
LANGUAGE plpgsql
SET search_path = pg_catalog
SET TimeZone = 'UTC'
AS $$
BEGIN

    PERFORM public.cat_audit_append(
        NEW.id,
        to_jsonb(NEW)
    );

    RETURN NEW;

END;
$$;


CREATE TRIGGER cat_audit_chain_insert

AFTER INSERT
ON public.audit_auditlog

FOR EACH ROW

EXECUTE FUNCTION public.cat_audit_insert();


CREATE FUNCTION public.cat_audit_immutable()
RETURNS TRIGGER
LANGUAGE plpgsql
SET search_path = pg_catalog
AS $$
BEGIN

    RAISE EXCEPTION
        'CAT SECURITY: Audit history is immutable.'

        USING ERRCODE = '42501';

    RETURN NULL;

END;
$$;


CREATE TRIGGER cat_audit_no_change

BEFORE UPDATE OR DELETE
ON public.audit_auditlog

FOR EACH ROW

EXECUTE FUNCTION public.cat_audit_immutable();


CREATE TRIGGER cat_audit_no_truncate

BEFORE TRUNCATE
ON public.audit_auditlog

FOR EACH STATEMENT

EXECUTE FUNCTION public.cat_audit_immutable();


CREATE TRIGGER cat_chain_no_change

BEFORE UPDATE OR DELETE
ON public.cat_audit_chain

FOR EACH ROW

EXECUTE FUNCTION public.cat_audit_immutable();


CREATE TRIGGER cat_chain_no_truncate

BEFORE TRUNCATE
ON public.cat_audit_chain

FOR EACH STATEMENT

EXECUTE FUNCTION public.cat_audit_immutable();


COMMIT;
