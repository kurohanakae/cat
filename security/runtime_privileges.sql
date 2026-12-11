
BEGIN;

-- Restrict database and schema creation.

REVOKE CREATE
ON DATABASE cat_dev
FROM PUBLIC, cat_runtime;

REVOKE TEMPORARY
ON DATABASE cat_dev
FROM PUBLIC, cat_runtime;

GRANT CONNECT
ON DATABASE cat_dev
TO cat_runtime;


REVOKE CREATE
ON SCHEMA public
FROM PUBLIC, cat_runtime;

GRANT USAGE
ON SCHEMA public
TO cat_runtime, cat_audit_owner;


-- Remove existing explicit runtime grants.

REVOKE ALL PRIVILEGES
ON ALL TABLES IN SCHEMA public
FROM cat_runtime;

REVOKE ALL PRIVILEGES
ON ALL SEQUENCES IN SCHEMA public
FROM cat_runtime;


-- Remove public access to application data.

REVOKE ALL PRIVILEGES
ON ALL TABLES IN SCHEMA public
FROM PUBLIC;

REVOKE ALL PRIVILEGES
ON ALL SEQUENCES IN SCHEMA public
FROM PUBLIC;


-- Runtime can read application tables.

GRANT SELECT
ON ALL TABLES IN SCHEMA public
TO cat_runtime;


-- Explicitly allow writes to operational tables.

GRANT INSERT, UPDATE, DELETE
ON TABLE

    public.django_session,

    public.devices_device,

    public.meetings_meetingfolder,

    public.meetings_meetingsequence,

    public.meetings_meeting,

    public.meetings_meetingattendee,

    public.meetings_meetingagenda,

    public.meetings_actionitem,

    public.meetings_actionassignment,

    public.meetings_evidence,

    public.people_person

TO cat_runtime;


-- Django updates last_login after authentication.
-- Do not grant runtime unrestricted account updates.

GRANT UPDATE (last_login)
ON TABLE public.accounts_user
TO cat_runtime;


-- Runtime can use normal application sequences.

GRANT USAGE, SELECT
ON ALL SEQUENCES IN SCHEMA public
TO cat_runtime;


-- Restrict direct writes to audit records.

REVOKE ALL PRIVILEGES
ON TABLE public.audit_auditlog
FROM PUBLIC, cat_runtime;

GRANT SELECT, INSERT
ON TABLE public.audit_auditlog
TO cat_runtime;


-- Completely isolate hash chain writes.

REVOKE ALL PRIVILEGES
ON TABLE public.cat_audit_chain
FROM PUBLIC, cat_runtime;

GRANT SELECT
ON TABLE public.cat_audit_chain
TO cat_runtime;


-- Transfer chain ownership to a non-login role.

ALTER TABLE public.cat_audit_chain
OWNER TO cat_audit_owner;


-- Restrict the hash chain identity sequence.

DO $$
DECLARE

    chain_sequence REGCLASS;

BEGIN

    chain_sequence :=
        pg_get_serial_sequence(
            'public.cat_audit_chain',
            'sequence'
        )::regclass;

    EXECUTE format(
        'REVOKE ALL PRIVILEGES ON SEQUENCE %s
         FROM PUBLIC, cat_runtime',
        chain_sequence
    );

    EXECUTE format(
        'GRANT USAGE, SELECT ON SEQUENCE %s
         TO cat_audit_owner',
        chain_sequence
    );

END;
$$;


-- Audit functions execute with restricted owner rights.

ALTER FUNCTION public.cat_audit_append(UUID, JSONB)
OWNER TO cat_audit_owner;

ALTER FUNCTION public.cat_audit_insert()
OWNER TO cat_audit_owner;

ALTER FUNCTION public.cat_audit_immutable()
OWNER TO cat_audit_owner;


ALTER FUNCTION public.cat_audit_insert()
SECURITY DEFINER;

ALTER FUNCTION public.cat_audit_insert()
SET search_path TO pg_catalog;

ALTER FUNCTION public.cat_audit_append(UUID, JSONB)
SET search_path TO pg_catalog;


-- Prevent applications from calling the chain
-- append function directly.

REVOKE ALL PRIVILEGES
ON FUNCTION public.cat_audit_append(UUID, JSONB)
FROM PUBLIC, cat_runtime;

REVOKE ALL PRIVILEGES
ON FUNCTION public.cat_audit_insert()
FROM PUBLIC, cat_runtime;

REVOKE ALL PRIVILEGES
ON FUNCTION public.cat_audit_immutable()
FROM PUBLIC, cat_runtime;


-- Verify critical security assumptions.

DO $$
BEGIN

    IF has_table_privilege(
        'cat_runtime',
        'public.audit_auditlog',
        'UPDATE'
    ) THEN

        RAISE EXCEPTION
            'Runtime must not update audit records';

    END IF;


    IF has_table_privilege(
        'cat_runtime',
        'public.audit_auditlog',
        'DELETE'
    ) THEN

        RAISE EXCEPTION
            'Runtime must not delete audit records';

    END IF;


    IF has_table_privilege(
        'cat_runtime',
        'public.audit_auditlog',
        'TRUNCATE'
    ) THEN

        RAISE EXCEPTION
            'Runtime must not truncate audit records';

    END IF;


    IF has_table_privilege(
        'cat_runtime',
        'public.cat_audit_chain',
        'INSERT'
    ) THEN

        RAISE EXCEPTION
            'Runtime must not insert chain records directly';

    END IF;


    IF has_function_privilege(
        'cat_runtime',
        'public.cat_audit_append(uuid,jsonb)',
        'EXECUTE'
    ) THEN

        RAISE EXCEPTION
            'Runtime must not execute chain append directly';

    END IF;

END;
$$;

COMMIT;
