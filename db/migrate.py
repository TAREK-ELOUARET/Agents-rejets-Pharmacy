"""Tiny auto-migration bootstrap for local/dev.

For production you should use Alembic properly. For now, this ensures tables exist.
"""
from db.session import engine
from db.models import Base  # noqa: F401

def main():
    Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    main()
