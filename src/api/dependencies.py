from src.data.storage import DatabaseManager

_db_manager = None

def get_db():
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager(db_path="data/marginalia_prod.db")
    try:
        yield _db_manager
    finally:
        # We don't close here if we want to reuse the connection in a singleton-like fashion
        # but for a simple FastAPI app we can just yield it.
        pass
