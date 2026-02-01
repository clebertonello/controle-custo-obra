BEGIN;

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- =====================================================================
-- Tabelas
-- =====================================================================

CREATE TABLE IF NOT EXISTS users (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    email text NOT NULL UNIQUE,
    password_hash text NOT NULL,
    name text NULL,
    is_active boolean NOT NULL DEFAULT true,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS projects (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name text NOT NULL,
    status text NOT NULL DEFAULT 'active',
    kind text NOT NULL DEFAULT 'other',
    address text NULL,
    start_date date NULL,
    end_date date NULL,
    budget_total numeric(14,2) NULL,
    notes text NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_projects_user_status ON projects (user_id, status);
CREATE INDEX IF NOT EXISTS idx_projects_user_created_at ON projects (user_id, created_at DESC);

CREATE TABLE IF NOT EXISTS categories (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name text NOT NULL,
    is_active boolean NOT NULL DEFAULT true,
    sort_order integer NOT NULL DEFAULT 0,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT uq_categories_user_name UNIQUE (user_id, name)
);

CREATE INDEX IF NOT EXISTS idx_categories_user_active ON categories (user_id, is_active);

CREATE TABLE IF NOT EXISTS vendors (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name text NOT NULL,
    doc text NULL,
    phone text NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_vendors_user_name ON vendors (user_id, name);

CREATE TABLE IF NOT EXISTS cost_entries (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    project_id uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    entry_date date NOT NULL,
    description text NOT NULL,
    entry_type text NOT NULL, -- 'goods' | 'service'
    category_id uuid NOT NULL REFERENCES categories(id),
    quantity numeric(14,4) NULL,
    unit text NULL,
    unit_price numeric(14,2) NULL,
    total_price numeric(14,2) NOT NULL,
    vendor_id uuid NULL REFERENCES vendors(id),
    payment_method text NULL, -- 'pix'|'credit'|'debit'|'cash'|'transfer'|'boleto'|'other'
    payment_status text NOT NULL DEFAULT 'paid', -- 'paid'|'pending'
    notes text NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_cost_entries_project_date ON cost_entries (project_id, entry_date DESC);
CREATE INDEX IF NOT EXISTS idx_cost_entries_user_date ON cost_entries (user_id, entry_date DESC);
CREATE INDEX IF NOT EXISTS idx_cost_entries_project_category ON cost_entries (project_id, category_id);
CREATE INDEX IF NOT EXISTS idx_cost_entries_project_type_date ON cost_entries (project_id, entry_type, entry_date);

-- =====================================================================
-- Constraints de domínio (simples, MVP)
-- =====================================================================

ALTER TABLE projects
    ADD CONSTRAINT chk_projects_status
    CHECK (status IN ('active', 'paused', 'finished', 'archived'));

ALTER TABLE projects
    ADD CONSTRAINT chk_projects_kind
    CHECK (kind IN ('residential', 'commercial', 'reform', 'other'));

ALTER TABLE cost_entries
    ADD CONSTRAINT chk_cost_entries_entry_type
    CHECK (entry_type IN ('goods', 'service'));

ALTER TABLE cost_entries
    ADD CONSTRAINT chk_cost_entries_payment_status
    CHECK (payment_status IN ('paid', 'pending'));

ALTER TABLE cost_entries
    ADD CONSTRAINT chk_cost_entries_total_price_nonneg
    CHECK (total_price >= 0);

COMMIT;
