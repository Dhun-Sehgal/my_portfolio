from sqlalchemy import create_engine, event, select, text
from sqlalchemy.orm import sessionmaker

from . import content
from .models import Base, Owner
from .security import hash_password


def connect(url):
    engine = create_engine(url, pool_pre_ping=True)
    if engine.dialect.name == "sqlite":
        @event.listens_for(engine, "connect")
        def _pragmas(conn, _):
            conn.execute("PRAGMA foreign_keys=ON")
            conn.execute("PRAGMA busy_timeout=5000")
    return engine, sessionmaker(engine, expire_on_commit=False)


def lock_down(engine):
    """PostgreSQL/Supabase: block Supabase's automatic public API from these tables.

    Row level security with no policies denies everyone except the table owner,
    which is the role this server connects as.
    """
    if engine.dialect.name != "postgresql":
        return
    with engine.begin() as c:
        roles = set(c.scalars(text("select rolname from pg_roles where rolname in ('anon','authenticated')")))
        for t in Base.metadata.sorted_tables:
            c.execute(text(f'ALTER TABLE "{t.name}" ENABLE ROW LEVEL SECURITY'))
            for role in roles:
                c.execute(text(f'REVOKE ALL ON "{t.name}" FROM "{role}"'))


def set_owner(db, email, password):
    """There is one owner. Running this again replaces the login."""
    email = email.strip().lower()
    hashed = hash_password(password)
    owner = db.scalars(select(Owner)).first()
    if owner:
        owner.email, owner.password_hash = email, hashed
        owner.session_version += 1
    else:
        db.add(Owner(email=email, password_hash=hashed))
    db.commit()


def init(engine, make_session):
    """Create missing tables; fill in and publish the starting content once."""
    Base.metadata.create_all(engine)
    lock_down(engine)
    with make_session() as db:
        if not content.latest(db):
            from .seed import CONTENT
            content.load(db, CONTENT)
            content.publish(db)
            db.commit()
