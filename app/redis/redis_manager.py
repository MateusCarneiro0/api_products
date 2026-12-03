from redis import Redis
from ..env_variables import redis_port, redis_host

GREEN = "\033[92m"
RED = "\033[91m"
RESET = "\033[0m"


class Redis_Client:
    def __init__(
        self, host=redis_host, /, port=redis_port, db=0, decode_responses=True
    ):
        self.r = (
            Redis(host=host, port=port, db=db, decode_responses=decode_responses)
            if host == "localhost" or host == "127.0.0.1"
            else Redis.from_url(host, db=db, decode_responses=decode_responses)
        )

    def healthy(self) -> bool:
        if self.r.ping():
            print(f"\n{GREEN}REDIS CONNECTION SUCESSFULLY{RESET}\n")
            return True
        else:
            print(f"\n{RED}REDIS CONNECTION WRONG{RESET}\n")
            return False

    def put_in_redis(self, key, id, acess_token=False, time=0):
        time_expires = 60 * 60 if acess_token else 7 * 24 * 60 * 60
        ttl_seconds = time if time else time_expires
        token_type = "acess_token" if acess_token else "refresh_token"

        return self.r.set(f"{token_type}:{id}:{key}", "Invalid", ex=ttl_seconds)

    def exists_in_redis(self, key, id, is_acess_token=True):
        token_type = "acess_token" if is_acess_token else "refresh_token"
        return self.r.exists(f"{token_type}:{id}:{key}")
