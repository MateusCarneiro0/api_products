from redis import Redis, RedisError
from ..env_variables import redis_port, redis_host

GREEN = "\033[92m"
RED = "\033[91m"
RESET = "\033[0m"


class Redis_Client:
    def __init__(
        self,
        host=redis_host,
        /,
        port=redis_port,
        db=0,
        decode_responses=True,
        user="",
        password="",
    ):
        url = (
            f"redis://{user}:{password}@{host}:{port}"
            if host in ("localhost", "127.0.0.1")
            else host
        )
        self.r = Redis.from_url(url=url, db=db, decode_responses=decode_responses)

    def healthy(self) -> bool:
        is_healthy = None
        try:
            is_healthy = self.r.ping()
        except RedisError as exc:
            print(
                f"\n{RED}REDIS CONNECTION WRONG{RESET}\n\ntype: {exc.error_type}\ndetails: {str(exc)}"
            )

        if is_healthy:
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
