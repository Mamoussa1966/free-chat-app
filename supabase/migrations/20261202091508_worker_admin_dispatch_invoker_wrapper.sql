-- Harden the PostgREST gateway boundary without changing its client contract.
-- The public RPC is an invoker wrapper. The privileged implementation is moved
-- into the non-exposed private_cloudflare schema and retains fixed-search_path,
-- JWT identity, operator allow-list, AAL2, payload and audit checks.
--
-- This migration does not enroll operators, call Cloudflare, or alter Worker
-- configuration. It preserves the Edge Function RPC name and parameters.

create or replace function private_cloudflare.worker_admin_dispatch_internal(
  p_operation text,
  p_worker_name text default null,
  p_payload jsonb default '{}'::jsonb,
  p_confirmation text default null,
  p_request_id uuid default null
)
returns jsonb
language plpgsql
security definer
set search_path to 'pg_catalog', 'auth', 'private_cloudflare'
as $function$
declare
  v_user_id uuid;
  v_claims jsonb;
  v_operator private_cloudflare.worker_admin_operators%rowtype;
  v_request_id uuid := coalesce(p_request_id, gen_random_uuid());
  v_payload jsonb := coalesce(p_payload, '{}'::jsonb);
  v_result jsonb;
  v_required_action text;
  v_ops text[];
  v_tags text[];
  v_environment text;
  v_allow_delete boolean;
  v_version_id uuid;
  v_compatibility_date date;
  v_denial_reason text;
begin
  v_user_id := auth.uid();
  v_claims := auth.jwt();

  if v_user_id is null
     or coalesce(v_claims->>'role', '') <> 'authenticated'
     or coalesce(v_claims->>'is_anonymous', 'false') = 'true'
     or not exists (
       select 1
         from auth.users u
        where u.id = v_user_id
          and not coalesce(u.is_anonymous, false)
          and u.deleted_at is null
          and (u.banned_until is null or u.banned_until <= now())
     ) then
    return jsonb_build_object('ok', false, 'code', 'authenticated_user_required');
  end if;

  perform set_config('app.worker_admin.actor_user_id', v_user_id::text, true);
  perform set_config('app.worker_admin.request_id', v_request_id::text, true);
  perform set_config('app.worker_admin.interface', 'supabase_authenticated_gateway', true);

  v_required_action := case when p_operation = 'list' then 'inspect' else p_operation end;

  if coalesce(p_operation, '') not in (
    'list','register','refresh_versions','update_metadata',
    'upload_version','deploy','rollback','set_policy'
  ) then
    v_denial_reason := 'unsupported_operation';
  else
    select * into v_operator
      from private_cloudflare.worker_admin_operators
     where user_id = v_user_id and enabled;

    if not found then
      v_denial_reason := 'operator_not_enrolled';
    elsif not (v_required_action = any(v_operator.allowed_actions)) then
      v_denial_reason := 'operator_action_not_allowed';
    elsif p_operation <> 'list' and coalesce(v_claims->>'aal', 'aal1') <> 'aal2' then
      v_denial_reason := 'aal2_required';
    end if;
  end if;

  if v_denial_reason is not null then
    insert into private_cloudflare.worker_admin_audit(
      worker_name, operation, http_status, api_success, result_summary
    ) values (
      coalesce(nullif(p_worker_name, ''), '__gateway__'),
      'gateway_denied:' || coalesce(nullif(p_operation, ''), 'unknown'),
      403, false,
      jsonb_build_object('reason', v_denial_reason, 'request_id', v_request_id)
    );
    return jsonb_build_object(
      'ok', false, 'code', 'admin_access_denied',
      'reason', v_denial_reason, 'request_id', v_request_id
    );
  end if;

  if jsonb_typeof(v_payload) <> 'object'
     or octet_length(v_payload::text) > 280000 then
    return jsonb_build_object('ok', false, 'code', 'invalid_payload', 'request_id', v_request_id);
  end if;

  if p_operation = 'list' then
    if p_worker_name is not null or v_payload <> '{}'::jsonb then
      return jsonb_build_object('ok', false, 'code', 'invalid_payload', 'request_id', v_request_id);
    end if;
    v_result := private_cloudflare.worker_admin_list();

  else
    if p_worker_name is null or p_worker_name !~ '^[a-z0-9][a-z0-9-]{0,62}$' then
      return jsonb_build_object('ok', false, 'code', 'invalid_worker_name', 'request_id', v_request_id);
    end if;

    case p_operation
      when 'register' then
        if (v_payload - array['environment','allowed_operations','allow_delete']::text[]) <> '{}'::jsonb
           or coalesce(jsonb_typeof(v_payload->'allowed_operations'), '') <> 'array'
           or nullif(v_payload->>'environment','') is null then
          return jsonb_build_object('ok', false, 'code', 'invalid_payload', 'request_id', v_request_id);
        end if;
        v_environment := v_payload->>'environment';
        if p_confirmation is distinct from 'REGISTER WORKER ' || p_worker_name || ' AS ' || v_environment then
          return jsonb_build_object('ok', false, 'code', 'confirmation_mismatch', 'request_id', v_request_id);
        end if;
        select array_agg(value) into v_ops
          from jsonb_array_elements_text(v_payload->'allowed_operations') as x(value);
        v_allow_delete := coalesce((v_payload->>'allow_delete')::boolean, false);
        if v_allow_delete or 'delete' = any(coalesce(v_ops, array[]::text[])) then
          return jsonb_build_object('ok', false, 'code', 'delete_not_supported_by_gateway', 'request_id', v_request_id);
        end if;
        v_result := private_cloudflare.worker_admin_register(
          p_worker_name, v_environment, coalesce(v_ops, array['inspect']::text[]), v_allow_delete
        );

      when 'refresh_versions' then
        if v_payload <> '{}'::jsonb or p_confirmation is not null then
          return jsonb_build_object('ok', false, 'code', 'invalid_payload', 'request_id', v_request_id);
        end if;
        v_result := private_cloudflare.worker_admin_refresh_versions(p_worker_name);

      when 'update_metadata' then
        if (v_payload - array['tags']::text[]) <> '{}'::jsonb
           or coalesce(jsonb_typeof(v_payload->'tags'), '') <> 'array' then
          return jsonb_build_object('ok', false, 'code', 'invalid_payload', 'request_id', v_request_id);
        end if;
        select array_agg(value) into v_tags
          from jsonb_array_elements_text(v_payload->'tags') as x(value);
        v_result := private_cloudflare.worker_admin_update_tags(
          p_worker_name, coalesce(v_tags, array[]::text[]), p_confirmation
        );

      when 'upload_version' then
        if (v_payload - array['module_js','message','compatibility_date']::text[]) <> '{}'::jsonb
           or nullif(v_payload->>'module_js','') is null
           or nullif(v_payload->>'message','') is null then
          return jsonb_build_object('ok', false, 'code', 'invalid_payload', 'request_id', v_request_id);
        end if;
        v_compatibility_date := coalesce(
          nullif(v_payload->>'compatibility_date','')::date, current_date
        );
        v_result := private_cloudflare.worker_admin_upload_module_version(
          p_worker_name, v_payload->>'module_js', v_payload->>'message',
          p_confirmation, v_compatibility_date
        );

      when 'deploy' then
        if (v_payload - array['version_id']::text[]) <> '{}'::jsonb
           or nullif(v_payload->>'version_id','') is null then
          return jsonb_build_object('ok', false, 'code', 'invalid_payload', 'request_id', v_request_id);
        end if;
        v_version_id := (v_payload->>'version_id')::uuid;
        v_result := private_cloudflare.worker_admin_deploy(
          p_worker_name, v_version_id, p_confirmation
        );

      when 'rollback' then
        if (v_payload - array['version_id']::text[]) <> '{}'::jsonb
           or nullif(v_payload->>'version_id','') is null then
          return jsonb_build_object('ok', false, 'code', 'invalid_payload', 'request_id', v_request_id);
        end if;
        v_version_id := (v_payload->>'version_id')::uuid;
        v_result := private_cloudflare.worker_admin_rollback(
          p_worker_name, v_version_id, p_confirmation
        );

      when 'set_policy' then
        if (v_payload - array['environment','allowed_operations','allow_delete']::text[]) <> '{}'::jsonb
           or nullif(v_payload->>'environment','') is null
           or coalesce(jsonb_typeof(v_payload->'allowed_operations'), '') <> 'array' then
          return jsonb_build_object('ok', false, 'code', 'invalid_payload', 'request_id', v_request_id);
        end if;
        v_environment := v_payload->>'environment';
        select array_agg(value) into v_ops
          from jsonb_array_elements_text(v_payload->'allowed_operations') as x(value);
        v_allow_delete := coalesce((v_payload->>'allow_delete')::boolean, false);
        if v_allow_delete or 'delete' = any(coalesce(v_ops, array[]::text[])) then
          return jsonb_build_object('ok', false, 'code', 'delete_not_supported_by_gateway', 'request_id', v_request_id);
        end if;
        v_result := private_cloudflare.worker_admin_set_policy(
          p_worker_name, v_environment, coalesce(v_ops, array[]::text[]),
          v_allow_delete, p_confirmation
        );

      else
        return jsonb_build_object('ok', false, 'code', 'unsupported_operation', 'request_id', v_request_id);
    end case;
  end if;

  return jsonb_build_object(
    'ok', coalesce((v_result->>'ok')::boolean, true),
    'request_id', v_request_id,
    'result', v_result
  );
end;
$function$;


revoke all on function private_cloudflare.worker_admin_dispatch_internal(text,text,jsonb,text,uuid)
  from public, anon, authenticated, service_role;

-- PostgREST does not expose this schema. USAGE is needed only so the public
-- invoker wrapper can resolve the schema-qualified internal function.
grant usage on schema private_cloudflare to authenticated;
grant execute on function private_cloudflare.worker_admin_dispatch_internal(text,text,jsonb,text,uuid)
  to authenticated;

create or replace function public.cloudflare_worker_admin_dispatch(
  p_operation text,
  p_worker_name text default null,
  p_payload jsonb default '{}'::jsonb,
  p_confirmation text default null,
  p_request_id uuid default null
)
returns jsonb
language sql
security invoker
set search_path to 'pg_catalog'
as $function$
  select private_cloudflare.worker_admin_dispatch_internal(
    p_operation,
    p_worker_name,
    p_payload,
    p_confirmation,
    p_request_id
  );
$function$;

revoke all on function public.cloudflare_worker_admin_dispatch(text,text,jsonb,text,uuid)
  from public, anon, service_role;
grant execute on function public.cloudflare_worker_admin_dispatch(text,text,jsonb,text,uuid)
  to authenticated;

comment on function private_cloudflare.worker_admin_dispatch_internal(text,text,jsonb,text,uuid) is
  'Private SECURITY DEFINER implementation behind the public SECURITY INVOKER RPC wrapper. Enforces authenticated identity, operator allow-list, per-action authorization, AAL2 and append-only audit.';
comment on function public.cloudflare_worker_admin_dispatch(text,text,jsonb,text,uuid) is
  'SECURITY INVOKER PostgREST gateway wrapper. Delegates only to the fixed-search_path private dispatcher; never exposes private tables or service-role credentials.';
