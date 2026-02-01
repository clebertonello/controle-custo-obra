import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

def main() -> None:
    conninfo = (
        f"postgresql://{os.environ['DB_USER']}:{os.environ['DB_PASSWORD']}"
        f"@{os.environ['DB_HOST']}:{os.environ['DB_PORT']}/{os.environ['DB_NAME']}"
    )

    with psycopg.connect(conninfo) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT current_user, current_database(), now()")
            row = cur.fetchone()
            print(row)

if __name__ == "__main__":
    main()
