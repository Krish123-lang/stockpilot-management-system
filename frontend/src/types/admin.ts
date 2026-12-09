export interface AuditLog {
  id: string;
  action: string;
  resource_type: string;
  resource_id: string | null;
  previous_values: Record<string, unknown>;
  new_values: Record<string, unknown>;
  actor_email: string | null;
  ip_address: string | null;
  correlation_id: string;
  created_at: string;
}

export interface MembershipRecord {
  id: string;
  user_email: string;
  role_name: string;
  is_active: boolean;
  created_at: string;
}

export interface RoleRecord {
  id: string;
  name: string;
  codename: string;
  is_system: boolean;
}

export interface OrganizationRecord {
  id: string;
  name: string;
  slug: string;
  is_active: boolean;
  configuration: Record<string, unknown>;
}
