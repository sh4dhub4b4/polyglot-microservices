import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from infrastructure.database import engine
from sqlalchemy import text

with engine.connect() as conn:
    conn.execute(text("DROP TYPE IF EXISTS tenanttype CASCADE"))
    conn.execute(text("DROP TABLE IF EXISTS assignments, billing_transactions, course_offerings, enrollments, pod_catalog, submissions, tenant_enabled_pods, tenants, users CASCADE"))
    conn.commit()
    print('All tables and tenanttype dropped')
