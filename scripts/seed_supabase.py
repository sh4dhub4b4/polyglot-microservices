"""Generate seed SQL for Supabase SQL Editor.
Run this locally, then paste the output into Supabase SQL Editor."""
import os, sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src', 'api-gateway', 'src'))

os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
from infrastructure.database import engine, Base
import infrastructure.orm_models

lines = []
lines.append('-- Enable required extensions')
lines.append('CREATE EXTENSION IF NOT EXISTS "ltree";')
lines.append('CREATE EXTENSION IF NOT EXISTS "pgcrypto";')
lines.append('')

for table in Base.metadata.sorted_tables:
    for col in table.columns:
        if col.name == 'id':
            lines.append(f'-- Table: {table.name}')
            break

    for col in table.columns:
        nullable = "NOT NULL" if not col.nullable else ""
        default = ""
        if col.default is not None:
            if hasattr(col.default, 'arg'):
                if callable(col.default.arg):
                    default = "DEFAULT gen_random_uuid()" if 'uuid' in col.name else ""
                else:
                    default = f"DEFAULT {col.default.arg}"
        lines.append(f'--   {col.name}: {col.type} {nullable} {default}')

lines.append('')
lines.append('-- Create all tables')
lines.append('')

for table in Base.metadata.sorted_tables:
    create_sql = str(
        table.create()
    ).strip()

    type_map = {
        'VARCHAR': 'VARCHAR(255)',
        'BOOLEAN': 'BOOLEAN',
        'INTEGER': 'INTEGER',
        'FLOAT': 'FLOAT',
        'DATETIME': 'TIMESTAMP WITH TIME ZONE',
        'DATE': 'DATE',
        'TEXT': 'TEXT',
        'UUID': 'UUID',
    }

    lines.append(create_sql)
    lines.append(';')
    lines.append('')

lines.append('-- ============================================')
lines.append('-- Seed Data')
lines.append('-- ============================================')
lines.append('')

lines.append('-- Pod Catalog')
pods = [
    ('cpp-basic', 'C++ Sandbox', 'eci-cpp-engine:latest', 'cpp', False, 1.0),
    ('python-ds', 'Python Data Science', 'eci-python-engine:latest', 'python', False, 1.5),
    ('java-basic', 'Java 21 JVM', 'eci-jvm-engine:latest', 'jvm', False, 1.2),
    ('csharp-dotnet', 'C# .NET 8.0', 'eci-dotnet-engine:latest', 'dotnet', False, 1.2),
    ('node-js', 'Node.js Engine', 'eci-node-engine:latest', 'javascript', False, 1.0),
    ('go-sys', 'Go 1.22', 'eci-go-engine:latest', 'go', False, 1.0),
    ('rust-sys', 'Rust Cargo', 'eci-rust-engine:latest', 'rust', False, 1.2),
    ('gui-opengl', 'OpenGL GUI', 'eci-gui-engine:latest', 'cpp', True, 3.0),
    ('gui-java', 'Java Swing GUI', 'eci-gui-engine:latest', 'jvm', True, 3.0),
    ('wasm-cpp', 'C++ WASM', 'eci-wasm-engine:latest', 'cpp', False, 1.0),
    ('wasm-rust', 'Rust WASM', 'eci-wasm-rust-engine:latest', 'rust', False, 1.0),
    ('wasm-go', 'Go WASM', 'eci-wasm-go-engine:latest', 'go', False, 1.0),
]
for p in pods:
    lines.append(
        f"INSERT INTO pod_catalog (id, name, language, is_gui, base_cost) "
        f"VALUES ('{p[0]}', '{p[1]}', '{p[3]}', {str(p[4]).lower()}, {p[5]}) "
        f"ON CONFLICT (id) DO NOTHING;"
    )

lines.append('')
lines.append('-- Dummy Tenant (University)')
lines.append(
    "INSERT INTO tenants (id, name, type, path, compute_credits, subscription_tier) "
    "VALUES ('12345678-1234-5678-1234-567812345678', 'University', 'university', 'university', 10000.0, 'Enterprise') "
    "ON CONFLICT (id) DO NOTHING;"
)

lines.append('')
lines.append('-- Map all pods to Dummy Tenant')
for p in pods:
    import uuid
    gen_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, p[0]))
    lines.append(
        f"INSERT INTO tenant_enabled_pods (id, tenant_path, pod_id) "
        f"VALUES ('{gen_id}', 'university', '{p[0]}') "
        f"ON CONFLICT (id) DO NOTHING;"
    )

with open(os.path.join(os.path.dirname(__file__), 'seed_supabase.sql'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print(f"Generated script/seed_supabase.sql ({len(lines)} lines)")
print("Paste the entire file into Supabase SQL Editor and run it.")
