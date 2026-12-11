BEGIN;
-- Run as maintenance owner on the intended database only.
REVOKE DELETE, TRUNCATE ON public.meetings_meeting FROM cat_runtime;
REVOKE ALL ON public.cat_audit_chain FROM PUBLIC, cat_runtime;
GRANT SELECT ON public.cat_audit_chain TO cat_runtime;
REVOKE UPDATE, DELETE, TRUNCATE ON public.audit_auditlog FROM PUBLIC, cat_runtime;
REVOKE EXECUTE ON FUNCTION public.cat_audit_append(uuid,jsonb) FROM PUBLIC, cat_runtime;
REVOKE EXECUTE ON FUNCTION public.cat_audit_insert() FROM PUBLIC, cat_runtime;
REVOKE CREATE ON SCHEMA public FROM PUBLIC, cat_runtime;
DO $$ BEGIN
 IF has_table_privilege('cat_runtime','public.meetings_meeting','DELETE') OR
    has_table_privilege('cat_runtime','public.audit_auditlog','UPDATE') OR
    has_table_privilege('cat_runtime','public.audit_auditlog','DELETE') OR
    has_table_privilege('cat_runtime','public.audit_auditlog','TRUNCATE') OR
    has_table_privilege('cat_runtime','public.cat_audit_chain','INSERT') OR
    has_function_privilege('cat_runtime','public.cat_audit_append(uuid,jsonb)','EXECUTE') THEN
  RAISE EXCEPTION 'Unsafe runtime privileges';
 END IF;
END $$;
COMMIT;
