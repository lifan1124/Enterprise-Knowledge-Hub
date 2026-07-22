from app.db.base import Base
from app.db.init_data import init_document_data, init_user_data
from app.db.session import SessionLocal, engine


def init_db():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        init_user_data(db)
        init_document_data(db)
    finally:
        db.close()


if __name__ == "__main__":
    init_db()