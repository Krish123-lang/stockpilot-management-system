import { useState } from "react";

import {
  useInvitationCreate,
  useMemberships,
  useRoles,
  useUpdateMembership,
} from "../hooks/useCatalog";

export function UserManagementPage() {
  const memberships = useMemberships();
  const roles = useRoles();
  const updateMembership = useUpdateMembership();
  const invite = useInvitationCreate();
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("");

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">User Management</h1>
        <p className="text-sm text-stone-500">Members and organization-scoped roles.</p>
      </div>

      <form
        className="card flex flex-wrap gap-3 p-4"
        onSubmit={(event) => {
          event.preventDefault();
          if (!email || !role) return;
          invite.mutate(
            { email, role },
            { onSuccess: () => { setEmail(""); setRole(""); } }
          );
        }}
      >
        <input
          className="input-field"
          placeholder="Invite by email"
          value={email}
          onChange={(event) => setEmail(event.target.value)}
        />
        <select className="input-field" value={role} onChange={(event) => setRole(event.target.value)}>
          <option value="">Role…</option>
          {roles.data?.map((item) => (
            <option key={item.id} value={item.id}>{item.name}</option>
          ))}
        </select>
        <button type="submit" className="btn-primary">Send invitation</button>
        {invite.isError && <p className="text-sm text-rose-700">Could not send invitation.</p>}
      </form>

      <div className="card divide-y divide-stone-100">
        {memberships.data?.map((member) => (
          <div key={member.id} className="flex items-center justify-between p-4 text-sm">
            <div>
              <p className="font-medium">{member.user_email}</p>
              <p className="text-xs text-stone-500">{member.role_name}</p>
            </div>
            <select
              className="input-field"
              defaultValue={roles.data?.find((item) => item.name === member.role_name)?.id}
              onChange={(event) =>
                updateMembership.mutate({
                  id: member.id,
                  payload: { role: event.target.value, is_active: member.is_active },
                })
              }
            >
              {roles.data?.map((item) => (
                <option key={item.id} value={item.id}>{item.name}</option>
              ))}
            </select>
          </div>
        ))}
        {memberships.isSuccess && memberships.data.length === 0 && (
          <p className="p-4 text-stone-500">No members yet.</p>
        )}
      </div>
    </section>
  );
}
