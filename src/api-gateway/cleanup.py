import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from infrastructure.database import engine
from sqlalchemy import text
with engine.connect() as conn:
    r = conn.execute(text("SELECT typname FROM pg_type WHERE typname IN ('tenanttype','userrole','enrollmentstatus')"))
    for row in r:
        conn.execute(text(f"DROP TYPE IF EXISTS {row[0]} CASCADE"))
    conn.commit()
    print('Dropped stale types')
