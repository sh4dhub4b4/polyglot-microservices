import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from infrastructure.database import engine
from sqlalchemy import text

with engine.connect() as conn:
    r = conn.execute(text("SELECT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'tenanttype')"))
    print('Before cleanup - tenanttype:', 'EXISTS' if r.scalar() else 'GONE')
    if r.scalar():
        conn.execute(text("DROP TYPE IF EXISTS tenanttype CASCADE"))
        conn.commit()
    r2 = conn.execute(text("SELECT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'tenanttype')"))
    print('After cleanup - tenanttype:', 'EXISTS' if r2.scalar() else 'GONE')
    
# Now get a NEW connection
with engine.connect() as conn2:
    r3 = conn2.execute(text("SELECT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'tenanttype')"))
    print('New connection - tenanttype:', 'EXISTS' if r3.scalar() else 'GONE')
