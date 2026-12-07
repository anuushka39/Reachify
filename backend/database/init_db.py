from backend.database.connection import Base, engine
# Import models so SQLAlchemy registers all table definitions.
from backend.models import database_models  # noqa: F401

#Add the database tables initialization--This is a convenient initial development setup. create_all() creates missing tables but does not modify existing tables when your schema changes. We'll use Alembic migrations for subsequent schema changes rather than relying on create_all() as a production migration strategy.
def init_db():
    Base.metadata.create_all(bind=engine)