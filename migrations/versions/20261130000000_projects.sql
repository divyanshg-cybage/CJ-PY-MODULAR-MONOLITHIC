-- TS-60: projects table (company admins create projects to organise work).
-- Carries the shared base columns (tenant_id, audit, soft-delete, timestamps)
-- and the same tenant-isolation RLS policy as every other tenant-owned table;
-- the canonical policy lives in migrations/policies/projects_rls.sql.

-- projects --------------------------------------------------------------------
CREATE TABLE "projects" (
    "id"          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    "tenant_id"   uuid NOT NULL,
    "name"        varchar(200) NOT NULL,
    "description" text         NOT NULL DEFAULT '',
    "status"      varchar(20)  NOT NULL DEFAULT 'active',
    "created_at"  timestamptz  NOT NULL DEFAULT now(),
    "updated_at"  timestamptz  NOT NULL DEFAULT now(),
    "deleted_at"  timestamptz,
    "created_by"  uuid,
    "updated_by"  uuid,
    CONSTRAINT "ck_projects_name_not_blank" CHECK (trim("name") <> ''),
    CONSTRAINT "ck_projects_status" CHECK ("status" IN ('active'))
);
CREATE INDEX "ix_projects_tenant_id" ON "projects" ("tenant_id");
CREATE INDEX "ix_projects_deleted_at" ON "projects" ("deleted_at");

ALTER TABLE "projects" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "projects" FORCE ROW LEVEL SECURITY;
CREATE POLICY "tenant_isolation" ON "projects"
    USING ("tenant_id" = current_setting('app.tenant_id', true)::uuid)
    WITH CHECK ("tenant_id" = current_setting('app.tenant_id', true)::uuid);
