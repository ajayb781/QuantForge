import json

from redis.exceptions import RedisError
from src.connectors.redis_connection import get_redis_connection


class CacheManager:

    def __init__(self):
        self.client = get_redis_connection()

    def get(self, key):
        try:
            data = self.client.get(key)

            if data is None:
                return None

            return json.loads(data)

        except (RedisError, ValueError):
            return None

    def set(self, key, data, ttl=300):
        try:
            serialized_data = json.dumps(data)

            self.client.set(
                key,
                serialized_data,
                ex=ttl
            )

            return True

        except (RedisError, TypeError, ValueError):
            return False

    def delete(self, key):
        try:
            return self.client.delete(key)

        except RedisError:
            return None