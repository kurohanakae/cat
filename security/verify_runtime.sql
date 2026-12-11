
SELECT

    current_user AS connected_user,

    current_database() AS connected_database;


SELECT

    rolname,

    rolsuper,

    rolcreatedb,

    rolcreaterole,

    rolreplication,

    rolbypassrls

FROM pg_roles

WHERE rolname = 'cat_runtime';


SELECT

    'Read meetings' AS permission,

    has_table_privilege(
        'cat_runtime',
        'public.meetings_meeting',
        'SELECT'
    ) AS allowed

UNION ALL

SELECT

    'Update meetings',

    has_table_privilege(
        'cat_runtime',
        'public.meetings_meeting',
        'UPDATE'
    )

UNION ALL

SELECT

    'Read audit',

    has_table_privilege(
        'cat_runtime',
        'public.audit_auditlog',
        'SELECT'
    )

UNION ALL

SELECT

    'Append audit',

    has_table_privilege(
        'cat_runtime',
        'public.audit_auditlog',
        'INSERT'
    )

UNION ALL

SELECT

    'Update audit',

    has_table_privilege(
        'cat_runtime',
        'public.audit_auditlog',
        'UPDATE'
    )

UNION ALL

SELECT

    'Delete audit',

    has_table_privilege(
        'cat_runtime',
        'public.audit_auditlog',
        'DELETE'
    )

UNION ALL

SELECT

    'Truncate audit',

    has_table_privilege(
        'cat_runtime',
        'public.audit_auditlog',
        'TRUNCATE'
    )

UNION ALL

SELECT

    'Insert hash chain directly',

    has_table_privilege(
        'cat_runtime',
        'public.cat_audit_chain',
        'INSERT'
    )

UNION ALL

SELECT

    'Update hash chain',

    has_table_privilege(
        'cat_runtime',
        'public.cat_audit_chain',
        'UPDATE'
    )

UNION ALL

SELECT

    'Delete hash chain',

    has_table_privilege(
        'cat_runtime',
        'public.cat_audit_chain',
        'DELETE'
    )

UNION ALL

SELECT

    'Execute chain append directly',

    has_function_privilege(
        'cat_runtime',
        'public.cat_audit_append(uuid,jsonb)',
        'EXECUTE'
    )

UNION ALL

SELECT

    'Create tables',

    has_schema_privilege(
        'cat_runtime',
        'public',
        'CREATE'
    );


SELECT

    trigger_name,

    event_manipulation,

    event_object_table,

    action_timing

FROM information_schema.triggers

WHERE event_object_table IN (

    'audit_auditlog',

    'cat_audit_chain'

)

ORDER BY

    event_object_table,

    trigger_name,

    event_manipulation;
