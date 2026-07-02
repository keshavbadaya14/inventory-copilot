from app.database.session import Base, engine


def init_db():
    """
    Create all database tables.
    """
    Base.metadata.create_all(bind=engine)