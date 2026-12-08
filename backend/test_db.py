import psycopg
from settings import settings

with psycopg.connect(settings.DATABASE_URL) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM api_sharks")
        sharks = cur.fetchall()
        print(sharks)