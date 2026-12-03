-- Gate Worker Admin dispatch on the owner GitHub identity being linked to
-- the very same authenticated Supabase user that is enrolled as the operator.
--
-- This is a NEW migration. It does not edit or re-run 20261202091508. If the
-- already-applied invoker/private wrapper migration is present, it reuses that
-- private implementation. On a fresh stack based on the older tracked schema,
-- it moves the existing SECURITY DEFINER implementation behind the same
-- private boundary before installing the owner-identity guard.

do $migration$
begin
  if to_regprocedure(
       'private_cloudflare.worker_admin_dispatch_internal(text,text,jsonb,text,uuid)'
     ) is null then
    if to_regprocedure(
         'public.cloudflare_worker_admin_dispatch(text,text,jsonb,text,uuid)'
       ) is null then
      raise exception 'Worker Admin dispatcher implementation is missing';
    end if;

    execute
      'alter function public.cloudflare_worker_admin_dispatch(text,text,jsonb,text,uuid) '
      'set schema private_cloudflare';
    execute
      'alter function private_cloudflare.cloudflare_worker_admin_dispatch(text,text,jsonb,text,uuid) '
      'rename to worker_admin_dispatch_internal';
  end if;
end
$migration$;

alter function private_cloudflare.worker_admin_dispatch_internal(
  text, text, jsonb, text, uuid
) security definer;

alter function private_cloudflare.worker_admin_dispatch_internal(
  text, text, jsonb, text, uuid
) set search_path to 'pg_catalog', 'auth', 'private_cloudflare';

revoke all on function private_cloudflare.worker_admin_dispatch_internal(
  text, text, jsonb, text, uuid
) from public, anon, service_role;

grant usage on schema private_cloudflare to authenticated;
grant execute on function private_cloudflare.worker_admin_dispatch_internal(
  text, text, jsonb, text, uuid
) to authenticated;

create or replace function private_cloudflare.worker_admin_owner_identity_guard(
  p_request_id uuid
)
returns boolean
language plpgsql
security definer
set search_path to 'pg_catalog', 'auth', 'private_cloudflare'
as $function$
declare
  v_user_id uuid := auth.uid();
  v_request_id uuid := coalesce(p_request_id, gen_random_uuid());
  v_owner_github_identity_count integer;
  v_all_github_identity_count integer;
begin
  if v_user_id is null then
    return false;
  end if;

  select count(*)::integer
    into v_owner_github_identity_count
    from auth.identities i
   where i.user_id = v_user_id
     and i.provider = 'github'
     and i.provider_id = '319539287';

  select count(*)::integer
    into v_all_github_identity_count
    from auth.identities i
   where i.user_id = v_user_id
     and i.provider = 'github';

  if v_owner_github_identity_count = 1
     and v_all_github_identity_count = 1 then
    return true;
  end if;

  perform set_config('app.worker_admin.actor_user_id', v_user_id::text, true);
  perform set_config('app.worker_admin.request_id', v_request_id::text, true);
  perform set_config('app.worker_admin.interface', 'supabase_authenticated_gateway', true);

  insert into private_cloudflare.worker_admin_audit(
    worker_name, operation, http_status, api_success, result_summary
  ) values (
    '__gateway__',
    'gateway_denied:owner_github_identity_required',
    403,
    false,
    jsonb_build_object(
      'reason', 'owner_github_identity_required',
      'request_id', v_request_id
    )
  );

  return false;
end;
$function$;

revoke all on function private_cloudflare.worker_admin_owner_identity_guard(uuid)
  from public, anon, service_role;
grant execute on function private_cloudflare.worker_admin_owner_identity_guard(uuid)
  to authenticated;

-- Read-only preflight for the application UI. It reveals only whether the
-- current authenticated user is already an enabled operator; it accepts no
-- user UUID and cannot enumerate other operators.
create or replace function private_cloudflare.worker_admin_is_current_operator()
returns boolean
language sql
stable
security definer
set search_path to 'pg_catalog', 'auth', 'private_cloudflare'
as $function$
  select auth.uid() is not null
     and (
       select count(*)::integer
         from private_cloudflare.worker_admin_operators o
        where o.enabled
     ) = 1
     and exists (
       select 1
         from private_cloudflare.worker_admin_operators o
        where o.user_id = auth.uid()
          and o.enabled
     );
$function$;

revoke all on function private_cloudflare.worker_admin_is_current_operator()
  from public, anon, service_role;
grant execute on function private_cloudflare.worker_admin_is_current_operator()
  to authenticated;

create or replace function public.cloudflare_worker_admin_identity_preflight()
returns boolean
language sql
security invoker
set search_path to 'pg_catalog'
as $function$
  select private_cloudflare.worker_admin_is_current_operator();
$function$;

revoke all on function public.cloudflare_worker_admin_identity_preflight()
  from public, anon, service_role;
grant execute on function public.cloudflare_worker_admin_identity_preflight()
  to authenticated;

create or replace function public.cloudflare_worker_admin_dispatch(
  p_operation text,
  p_worker_name text default null,
  p_payload jsonb default '{}'::jsonb,
  p_confirmation text default null,
  p_request_id uuid default null
)
returns jsonb
language plpgsql
security invoker
set search_path to 'pg_catalog'
as $function$
declare
  v_request_id uuid := coalesce(p_request_id, gen_random_uuid());
begin
  if not private_cloudflare.worker_admin_owner_identity_guard(v_request_id) then
    return jsonb_build_object(
      'ok', false,
      'code', 'admin_access_denied',
      'reason', 'owner_github_identity_required',
      'request_id', v_request_id
    );
  end if;

  return private_cloudflare.worker_admin_dispatch_internal(
    p_operation,
    p_worker_name,
    p_payload,
    p_confirmation,
    v_request_id
  );
end;
$function$;

revoke all on function public.cloudflare_worker_admin_dispatch(
  text, text, jsonb, text, uuid
) from public, anon, service_role;
grant execute on function public.cloudflare_worker_admin_dispatch(
  text, text, jsonb, text, uuid
) to authenticated;

comment on function private_cloudflare.worker_admin_owner_identity_guard(uuid) is
  'Fail-closed guard: current Auth UUID must own exactly one GitHub identity whose provider_id is the repository owner ID 319539287. Denials are audited without exposing identity data.';
comment on function public.cloudflare_worker_admin_dispatch(text,text,jsonb,text,uuid) is
  'SECURITY INVOKER Worker Admin gateway. Requires the current Auth user to own the exact GitHub owner identity before the private allow-list, AAL2 and operation policy checks.';
