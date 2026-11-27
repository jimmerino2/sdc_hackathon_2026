-- roadmap_replace(): swap a profile's roadmap for a role in one transaction. The backend used to delete the old roadmap
-- and then insert the new one in separate calls, so a failed insert lost the old roadmap and all its progress.
-- p_roadmap is one roadmap row and p_details its roadmap_detail rows, as JSON. Columns left out keep their defaults.
create function public.roadmap_replace(p_roadmap jsonb, p_details jsonb) returns void
language plpgsql as $$
begin
    delete from public.roadmap
        where profile_id = (p_roadmap->>'profile_id')::uuid and onet_code = p_roadmap->>'onet_code';  -- details cascade
    insert into public.roadmap (roadmap_id, profile_id, onet_code, section, unit, status, section_titles, priority_skills)
        select roadmap_id, profile_id, onet_code, section, unit, status, section_titles, coalesce(priority_skills, '{}')
        from jsonb_populate_record(null::public.roadmap, p_roadmap);
    insert into public.roadmap_detail (roadmap_id, onet_code, skill_id, section, unit, status, completed_at,
                                       previous_nodes, previous_nodes_required)
        select roadmap_id, onet_code, skill_id, section, unit, status, completed_at,
               coalesce(previous_nodes, '{}'), coalesce(previous_nodes_required, true)
        from jsonb_populate_recordset(null::public.roadmap_detail, p_details);
end;
$$;
