
import logging

from app.database.connection import Base, engine
from app.database import models

logging.basicConfig(level=logging.INFO)


def main():

    try:
        Base.metadata.create_all(bind=engine)

        print("MariaDB connected successfully.")
        print("Database tables created successfully.")

        print("\nCreated tables:")

        for table_name in Base.metadata.tables:
            print(f"- {table_name}")

    except Exception:
        logging.exception("Database initialization failed")
        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
