import { useEffect, useState } from "react";

import { useOrganizations, useUpdateOrganization } from "../hooks/useCatalog";

export function OrganizationSettingsPage() {
  const organizations = useOrganizations();
  const update = useUpdateOrganization();
  const organization = organizations.data?.[0];
  const [name, setName] = useState("");

  useEffect(() => {
    if (organization) setName(organization.name);
  }, [organization]);

  return (
    <section className="space-y-4">
      <div>
        <h1 className="text-2xl font-semibold">Organization Settings</h1>
        <p className="text-sm text-stone-500">Changes require the settings.manage permission.</p>
      </div>
      <form
        className="card flex flex-wrap gap-3 p-4"
        onSubmit={(event) => {
          event.preventDefault();
          if (organization && name) update.mutate({ id: organization.id, name });
        }}
      >
        <input className="input-field" value={name} onChange={(event) => setName(event.target.value)} />
        <button type="submit" className="btn-primary">Save</button>
        {update.isSuccess && <p className="text-sm text-emerald-700">Saved.</p>}
        {update.isError && <p className="text-sm text-rose-700">Could not save settings.</p>}
      </form>
      {organization && (
        <div className="card p-4 text-sm text-stone-600">
          <p>Slug: <code>{organization.slug}</code></p>
          <p>Status: {organization.is_active ? "Active" : "Inactive"}</p>
        </div>
      )}
    </section>
  );
}
