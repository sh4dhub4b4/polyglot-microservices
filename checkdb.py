import sys; sys.path.insert(0, 'src')
sys.path.insert(0, 'E:\\Cores of ACE\\polyglot-microservices-platform\\src\\api-gateway\\src')
from infrastructure.database import engine
from sqlalchemy import text
with engine.connect() as conn:
    r = conn.execute(text("SELECT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'alembic_version')"))
    print('alembic_version table:', r.scalar())
    r = conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'"))
    print('Tables:', sorted([t[0] for t in r]))
    r = conn.execute(text("SELECT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'tenanttype')"))
    print('tenanttype enum:', r.scalar())
    r = conn.execute(text("SELECT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'course_catalog')"))
    print('course_catalog table:', r.scalar())
