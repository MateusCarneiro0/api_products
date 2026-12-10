from dotenv import load_dotenv
import os

load_dotenv()
url: str = os.getenv("DATABASE_URL", "")

treated_uri = ""

if url.startswith("postgres://"):
    treated_uri = url.replace("postgres://", "postgresql://", 1)
else:
    treated_uri = url

secret_key_jwt = os.getenv("JWT_SECRET_KEY_APP", "COLOQUE UMA CHAVE IMEDIATAMENTE")
algorithm = os.getenv("ALGORITHM", "HS256")
is_dev = os.getenv("DEV", "true") == "true"
port = int(os.getenv("PORT", 5000))
client_site = os.getenv("CLIENT_SITE", "localhost:3000")
host = os.getenv("HOST")
redis_port = int(os.getenv("REDIS_PORT", 6379))
redis_host = os.getenv("REDIS_URL", "localhost")
