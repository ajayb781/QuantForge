from src.cache.cache_manager import CacheManager

cache = CacheManager()

data = {
    "symbol": "SBIN.NS",
    "price": 1120,
    "volume": 500000
}

cache.set("test:stock", data, ttl=60)

result = cache.get("test:stock")

print("Cached data:", result)
print("Data type:", type(result))

cache.delete("test:stock")

print("After deletion:", cache.get("test:stock"))