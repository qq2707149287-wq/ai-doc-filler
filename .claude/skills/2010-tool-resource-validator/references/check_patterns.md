# 外部资源检测模式参考

本文档提供各类外部资源的检测方法，供 AI 动态执行时参考。

## 1. URL 可访问性检查

### 通用 HTTP 检查
```python
import httpx

def check_url(url: str, timeout: int = 10) -> dict:
    try:
        response = httpx.get(url, timeout=timeout, follow_redirects=True)
        return {
            "status": "ok" if 200 <= response.status_code < 400 else "failed",
            "http_status": response.status_code,
            "response_time_ms": response.elapsed.total_seconds() * 1000
        }
    except httpx.TimeoutException:
        return {"status": "failed", "message": "连接超时"}
    except httpx.RequestError as e:
        return {"status": "failed", "message": str(e)}
```

---

## 2. API 服务验证

### OpenRouter / OpenAI 兼容 API
```python
# 验证端点: GET {base_url}/models
# 需要 Authorization: Bearer {api_key}
headers = {"Authorization": f"Bearer {api_key}"}
response = httpx.get(f"{base_url}/models", headers=headers)
# 成功: 200 + 返回模型列表
```

### 通用 REST API
```python
# 常见健康检查端点:
# - /health
# - /api/health
# - /status
# - /ping
# - /
```

---

## 3. 包依赖验证

### Python (PyPI)
```python
# API: https://pypi.org/pypi/{package}/json
response = httpx.get(f"https://pypi.org/pypi/{package}/json")
data = response.json()
latest_version = data["info"]["version"]
available_versions = list(data["releases"].keys())
```

### Node.js (npm)
```python
# API: https://registry.npmjs.org/{package}
response = httpx.get(f"https://registry.npmjs.org/{package}")
data = response.json()
latest_version = data["dist-tags"]["latest"]
```

### Go (pkg.go.dev)
```python
# 检查: https://pkg.go.dev/{module}
# 或使用 proxy.golang.org
```

---

## 4. 数据库连接验证

### PostgreSQL
```python
import psycopg2
conn = psycopg2.connect(
    host=os.getenv("PG_HOST"),
    port=os.getenv("PG_PORT", 5432),
    database=os.getenv("PG_DATABASE"),
    user=os.getenv("PG_USERNAME"),
    password=os.getenv("PG_PASSWORD")
)
cur = conn.cursor()
cur.execute("SELECT 1")
# 成功: 无异常
```

### MySQL
```python
import pymysql
conn = pymysql.connect(
    host=os.getenv("MYSQL_HOST"),
    port=int(os.getenv("MYSQL_PORT", 3306)),
    database=os.getenv("MYSQL_DATABASE"),
    user=os.getenv("MYSQL_USER"),
    password=os.getenv("MYSQL_PASSWORD")
)
```

### MongoDB
```python
from pymongo import MongoClient
client = MongoClient(os.getenv("MONGO_URI"))
client.admin.command("ping")
```

### Redis
```python
import redis
r = redis.Redis(
    host=os.getenv("REDIS_HOST"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    password=os.getenv("REDIS_PASSWORD")
)
r.ping()
```

### Elasticsearch
```python
from elasticsearch import Elasticsearch
es = Elasticsearch(os.getenv("ES_URL"))
es.ping()
```

---

## 5. 消息队列验证

### RabbitMQ
```python
import pika
connection = pika.BlockingConnection(
    pika.URLParameters(os.getenv("RABBITMQ_URL"))
)
channel = connection.channel()
```

### Kafka
```python
from kafka import KafkaAdminClient
admin = KafkaAdminClient(
    bootstrap_servers=os.getenv("KAFKA_BROKERS").split(",")
)
```

---

## 6. 云服务验证

### AWS S3
```python
import boto3
s3 = boto3.client("s3")
s3.list_buckets()  # 验证凭证
```

### 阿里云 OSS
```python
import oss2
auth = oss2.Auth(access_key_id, access_key_secret)
bucket = oss2.Bucket(auth, endpoint, bucket_name)
bucket.get_bucket_info()
```

---

## 7. .env 变量名识别模式

### 常见数据库相关变量名
```
PG_*, POSTGRES_*, POSTGRESQL_*
MYSQL_*, MARIADB_*
MONGO_*, MONGODB_*
REDIS_*
ES_*, ELASTICSEARCH_*
```

### 常见 API 服务变量名
```
*_API_KEY, *_SECRET_KEY, *_ACCESS_KEY
*_BASE_URL, *_ENDPOINT, *_URL
OPENROUTER_*, OPENAI_*, ANTHROPIC_*
```

### 常见云服务变量名
```
AWS_*, S3_*
ALIYUN_*, OSS_*
GCP_*, GOOGLE_*
AZURE_*
```
