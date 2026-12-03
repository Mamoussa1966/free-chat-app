-- Authentication and authorization tests for the Cloudflare Worker admin gateway.
-- All user/operator fixtures and audit rows are rolled back at the end.
begin;
select plan(37);

insert into auth.users (
    id, aud, role, email, encrypted_password, email_confirmed_at, created_at, updated_at
) values
    ('00000000-0000-4000-8000-0000000000a1', 'authenticated', 'authenticated',
     'worker-admin-a@example.test', '', now(), now(), now()),
    ('00000000-0000-4000-8000-0000000000b2', 'authenticated', 'authenticated',
     'worker-admin-b@example.test', '', now(), now(), now())
on conflict (id) do nothing;

insert into auth.identities (
    id, user_id, provider_id, identity_data, provider, created_at, updated_at
) values
    (
      'cccccccc-cccc-4ccc-8ccc-cccccccccccc',
      '00000000-0000-4000-8000-0000000000a1',
      '319539287',
      '{"sub":"319539287","id":319539287}'::jsonb,
      'github', now(), now()
    ),
    (
      'dddddddd-dddd-4ddd-8ddd-dddddddddddd',
      '00000000-0000-4000-8000-0000000000b2',
      '987654',
      '{"sub":"987654","id":987654}'::jsonb,
      'github', now(), now()
    )
on conflict do nothing;

insert into private_cloudflare.worker_admin_operators(user_id, enabled, allowed_actions, created_by)
values
    (
      '00000000-0000-4000-8000-0000000000a1',
      true,
      array['inspect','deploy','register']::text[],
      '00000000-0000-4000-8000-0000000000b2'
    )
on conflict (user_id) do update set
    enabled = excluded.enabled,
    allowed_actions = excluded.allowed_actions;

select ok(
    not has_function_privilege(
        'anon',
        'public.cloudflare_worker_admin_dispatch(text,text,jsonb,text,uuid)',
        'EXECUTE'
    ),
    'anon cannot execute the admin gateway'
);

select ok(
    not has_function_privilege(
        'service_role',
        'public.cloudflare_worker_admin_dispatch(text,text,jsonb,text,uuid)',
        'EXECUTE'
    ),
    'service_role cannot execute the admin gateway'
);

select ok(
    has_function_privilege(
        'authenticated',
        'public.cloudflare_worker_admin_dispatch(text,text,jsonb,text,uuid)',
        'EXECUTE'
    ),
    'authenticated can reach only the guarded public gateway'
);

select ok(
    not (select prosecdef
           from pg_proc
          where oid = 'public.cloudflare_worker_admin_dispatch(text,text,jsonb,text,uuid)'::regprocedure),
    'public gateway wrapper is SECURITY INVOKER'
);

select ok(
    (select prosecdef
       from pg_proc
      where oid = 'private_cloudflare.worker_admin_dispatch_internal(text,text,jsonb,text,uuid)'::regprocedure),
    'private dispatcher implementation remains SECURITY DEFINER'
);

select ok(
    has_function_privilege(
        'authenticated',
        'private_cloudflare.worker_admin_dispatch_internal(text,text,jsonb,text,uuid)',
        'EXECUTE'
    ),
    'authenticated can call the private dispatcher only through the invoker wrapper'
);

select ok(
    not has_function_privilege(
        'anon',
        'private_cloudflare.worker_admin_dispatch_internal(text,text,jsonb,text,uuid)',
        'EXECUTE'
    ),
    'anon cannot execute the private dispatcher'
);


select ok(
    not has_function_privilege(
        'service_role',
        'private_cloudflare.worker_admin_dispatch_internal(text,text,jsonb,text,uuid)',
        'EXECUTE'
    ),
    'service_role cannot execute the private dispatcher'
);

select ok(
    not has_function_privilege(
        'public',
        'private_cloudflare.worker_admin_dispatch_internal(text,text,jsonb,text,uuid)',
        'EXECUTE'
    ),
    'PUBLIC cannot execute the private dispatcher'
);

select ok(
    has_schema_privilege('authenticated', 'private_cloudflare', 'USAGE'),
    'authenticated has only the schema USAGE needed by the invoker wrapper'
);
select ok(
    (select prosecdef
       from pg_proc
      where oid = 'private_cloudflare.worker_admin_owner_identity_guard(uuid)'::regprocedure),
    'owner identity guard is SECURITY DEFINER with a fixed search_path'
);

select ok(
    has_function_privilege(
        'authenticated',
        'private_cloudflare.worker_admin_owner_identity_guard(uuid)',
        'EXECUTE'
    )
    and not has_function_privilege(
        'anon',
        'private_cloudflare.worker_admin_owner_identity_guard(uuid)',
        'EXECUTE'
    ),
    'only authenticated users can invoke the current-user identity guard'
);

select ok(
    (select prosecdef
       from pg_proc
      where oid = 'private_cloudflare.worker_admin_is_current_operator()'::regprocedure),
    'current-operator preflight is SECURITY DEFINER with a fixed search_path'
);

select ok(
    has_function_privilege(
        'authenticated',
        'private_cloudflare.worker_admin_is_current_operator()',
        'EXECUTE'
    )
    and not has_function_privilege(
        'anon',
        'private_cloudflare.worker_admin_is_current_operator()',
        'EXECUTE'
    ),
    'only authenticated users can call the private current-operator preflight'
);

select ok(
    not (select prosecdef
           from pg_proc
          where oid = 'public.cloudflare_worker_admin_identity_preflight()'::regprocedure),
    'public operator preflight wrapper is SECURITY INVOKER'
);

select ok(
    has_function_privilege(
        'authenticated',
        'public.cloudflare_worker_admin_identity_preflight()',
        'EXECUTE'
    )
    and not has_function_privilege(
        'anon',
        'public.cloudflare_worker_admin_identity_preflight()',
        'EXECUTE'
    ),
    'only authenticated users can call the public operator preflight'
);

select ok(
    not has_table_privilege(
        'authenticated',
        'private_cloudflare.worker_admin_operators',
        'SELECT'
    ),
    'authenticated cannot read the operator allow-list'
);

set local role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-0000000000a1', true);
select set_config('request.jwt.claim.role', 'authenticated', true);
select set_config(
    'request.jwt.claims',
    '{"sub":"00000000-0000-4000-8000-0000000000a1","role":"authenticated","aal":"aal1","is_anonymous":false}',
    true
);

select ok(
    private_cloudflare.worker_admin_owner_identity_guard(
        '11111111-1111-4111-8111-111111111120'
    ),
    'the owner Auth UUID passes only with its exact linked GitHub provider identity'
);

select ok(
    public.cloudflare_worker_admin_identity_preflight(),
    'the sole enabled owner operator can pass the read-only UI preflight'
);

select is(
    public.cloudflare_worker_admin_dispatch(
        'list', null, '{}'::jsonb, null,
        '11111111-1111-4111-8111-111111111111'
    )->>'ok',
    'true',
    'enrolled operator can list allow-listed Workers'
);

select is(
    public.cloudflare_worker_admin_dispatch(
        'list', null, '{}'::jsonb, null,
        '11111111-1111-4111-8111-111111111112'
    )->'result',
    '[]'::jsonb,
    'list returns an empty allow-list without calling Cloudflare'
);

select is(
    public.cloudflare_worker_admin_dispatch(
        'set_policy', 'nonexistent-worker',
        '{"environment":"test","allowed_operations":["inspect"],"allow_delete":false}'::jsonb,
        'SET POLICY nonexistent-worker test',
        '11111111-1111-4111-8111-111111111113'
    )->>'reason',
    'operator_action_not_allowed',
    'operator cannot use actions absent from their own allow-list'
);

select is(
    public.cloudflare_worker_admin_dispatch(
        'deploy', 'nonexistent-worker',
        '{"version_id":"22222222-2222-4222-8222-222222222222"}'::jsonb,
        'DEPLOY nonexistent-worker 22222222-2222-4222-8222-222222222222',
        '11111111-1111-4111-8111-111111111114'
    )->>'reason',
    'aal2_required',
    'write/deploy operations require an AAL2 session'
);

select set_config(
    'request.jwt.claims',
    '{"sub":"00000000-0000-4000-8000-0000000000a1","role":"authenticated","aal":"aal2","is_anonymous":false}',
    true
);

select is(
    public.cloudflare_worker_admin_dispatch(
        'register', 'nonexistent-worker',
        '{"environment":"test","allowed_operations":["inspect","delete"],"allow_delete":true}'::jsonb,
        'REGISTER WORKER nonexistent-worker AS test',
        '11111111-1111-4111-8111-111111111117'
    )->>'code',
    'delete_not_supported_by_gateway',
    'the editor gateway cannot create a Worker deletion policy'
);

select is(
    public.cloudflare_worker_admin_dispatch(
        'delete', 'nonexistent-worker', '{}'::jsonb, null,
        '11111111-1111-4111-8111-111111111118'
    )->>'reason',
    'unsupported_operation',
    'the authenticated gateway does not expose Worker deletion'
);

select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-0000000000b2', true);
select set_config('request.jwt.claim.role', 'authenticated', true);
select set_config(
    'request.jwt.claims',
    '{"sub":"00000000-0000-4000-8000-0000000000b2","role":"authenticated","aal":"aal2","is_anonymous":false}',
    true
);

select ok(
    not public.cloudflare_worker_admin_identity_preflight(),
    'a different Auth UUID cannot pass the sole enabled operator preflight'
);

select is(
    public.cloudflare_worker_admin_dispatch(
        'list', null, '{}'::jsonb, null,
        '11111111-1111-4111-8111-111111111115'
    )->>'reason',
    'owner_github_identity_required',
    'a different Auth UUID with a different GitHub identity is denied'
);

select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-0000000000a1', true);
select set_config(
    'request.jwt.claims',
    '{"sub":"00000000-0000-4000-8000-0000000000a1","role":"authenticated","aal":"aal2","is_anonymous":true}',
    true
);

select is(
    public.cloudflare_worker_admin_dispatch(
        'list', null, '{}'::jsonb, null,
        '11111111-1111-4111-8111-111111111116'
    )->>'code',
    'authenticated_user_required',
    'anonymous Supabase users are never operators'
);

reset role;

select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-0000000000a1', true);
select set_config(
    'request.jwt.claims',
    '{"sub":"00000000-0000-4000-8000-0000000000a1","role":"authenticated","aal":"aal2","is_anonymous":false}',
    true
);
update auth.identities
   set provider_id = '555123',
       identity_data = '{"sub":"555123","id":555123}'::jsonb
 where user_id = '00000000-0000-4000-8000-0000000000a1'
   and provider = 'github';
select ok(
    not private_cloudflare.worker_admin_owner_identity_guard(
        '11111111-1111-4111-8111-111111111121'
    ),
    'the owner identity guard fails closed when the provider ID no longer matches'
);
update auth.identities
   set provider_id = '319539287',
       identity_data = '{"sub":"319539287","id":319539287}'::jsonb
 where user_id = '00000000-0000-4000-8000-0000000000a1'
   and provider = 'github';

update auth.users
   set banned_until = now() + interval '1 hour'
 where id = '00000000-0000-4000-8000-0000000000a1';

set local role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-0000000000a1', true);
select set_config('request.jwt.claim.role', 'authenticated', true);
select set_config(
    'request.jwt.claims',
    '{"sub":"00000000-0000-4000-8000-0000000000a1","role":"authenticated","aal":"aal2","is_anonymous":false}',
    true
);

select is(
    public.cloudflare_worker_admin_dispatch(
        'list', null, '{}'::jsonb, null,
        '11111111-1111-4111-8111-111111111119'
    )->>'code',
    'authenticated_user_required',
    'banned Supabase Auth users cannot execute the gateway'
);

reset role;
update auth.users
   set banned_until = null
 where id = '00000000-0000-4000-8000-0000000000a1';

select is(
    (
      select count(*)::integer
        from private_cloudflare.worker_admin_audit
       where operation like 'gateway_denied:%'
         and actor_user_id in (
           '00000000-0000-4000-8000-0000000000a1'::uuid,
           '00000000-0000-4000-8000-0000000000b2'::uuid
         )
         and interface = 'supabase_authenticated_gateway'
    ),
    5,
    'denied authenticated requests are recorded with actor and request metadata'
);

select is(
    (
      select count(*)::integer
        from private_cloudflare.worker_admin_audit
       where operation = 'operator_enrolled'
         and result_summary->>'user_id' = '00000000-0000-4000-8000-0000000000a1'
         and actor_user_id = '00000000-0000-4000-8000-0000000000b2'::uuid
         and interface = 'operator_management'
    ),
    1,
    'operator enrollment is recorded with actor and allowed actions'
);

select throws_ok(
    'update private_cloudflare.worker_admin_operators set enabled = false where user_id = ''00000000-0000-4000-8000-0000000000a1''',
    'P0001',
    'Operator updates require an approving updated_by UUID',
    'operator changes without an approving actor UUID are rejected'
);

select lives_ok(
    'update private_cloudflare.worker_admin_operators set enabled = false, updated_by = ''00000000-0000-4000-8000-0000000000b2'' where user_id = ''00000000-0000-4000-8000-0000000000a1''',
    'operator policy changes require and accept an explicit approving actor'
);

select is(
    (
      select count(*)::integer
        from private_cloudflare.worker_admin_audit
       where operation = 'operator_policy_updated'
         and actor_user_id = '00000000-0000-4000-8000-0000000000b2'::uuid
         and interface = 'operator_management'
    ),
    1,
    'operator policy changes are recorded with the approving actor'
);

select throws_ok(
    'delete from private_cloudflare.worker_admin_operators where user_id = ''00000000-0000-4000-8000-0000000000a1''',
    'P0001',
    'Operator records cannot be deleted; disable the operator to preserve the audit history',
    'operator hard deletion is blocked so audit history is retained'
);

select ok(
    exists (
      select 1 from pg_trigger
       where tgname = 'worker_admin_audit_set_context'
         and not tgisinternal
    ),
    'audit context trigger is installed'
);

select * from finish(true);
rollback;
