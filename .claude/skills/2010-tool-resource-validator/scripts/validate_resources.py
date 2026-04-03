import httpx
import os
import time
import json
from datetime import datetime

# Resources identified
RESOURCES = {
    "OpenRouter API": {
        "type": "API",
        "base_url": "https://openrouter.ai/api/v1",
        "api_key": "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",
        "critical": True
    },
    "PostgreSQL": {
        "type": "Database",
        "host": "pgm-bp1eroug7460f20vro.pg.rds.aliyuncs.com",
        "port": 5432,
        "database": "suggestion_collection_system",
        "user": "suggestion_collection_system",
        "password": "1_52Dzhp",
        "critical": True
    },
    "MySQL": {
        "type": "Database",
        "host": "rm-bp16830j2nm4h3bsdoo.mysql.rds.aliyuncs.com",
        "port": 3306,
        "user": "review_pollution",
        "password": "1_52Dzhp",
        "database": "review_pollution_db",
        "critical": False
    }
}

def check_openrouter(resource):
    url = f"{resource['base_url']}/models"
    headers = {"Authorization": f"Bearer {resource['api_key']}"}
    start_time = time.time()
    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.get(url, headers=headers)
            elapsed = (time.time() - start_time) * 1000
            if response.status_code == 200:
                return {"status": "ok", "response_time_ms": elapsed}
            else:
                return {"status": "failed", "message": f"HTTP {response.status_code}: {response.text[:100]}"}
    except Exception as e:
        return {"status": "failed", "message": str(e)}

def check_postgresql(resource):
    try:
        import psycopg2
        start_time = time.time()
        conn = psycopg2.connect(
            host=resource['host'],
            port=resource['port'],
            database=resource['database'],
            user=resource['user'],
            password=resource['password'],
            connect_timeout=5
        )
        elapsed = (time.time() - start_time) * 1000
        conn.close()
        return {"status": "ok", "response_time_ms": elapsed}
    except ImportError:
        return {"status": "failed", "message": "psycopg2 not installed"}
    except Exception as e:
        return {"status": "failed", "message": str(e)}

def check_mysql(resource):
    try:
        import pymysql
        start_time = time.time()
        conn = pymysql.connect(
            host=resource['host'],
            port=resource['port'],
            user=resource['user'],
            password=resource['password'],
            database=resource['database'],
            connect_timeout=5
        )
        elapsed = (time.time() - start_time) * 1000
        conn.close()
        return {"status": "ok", "response_time_ms": elapsed}
    except ImportError:
        return {"status": "failed", "message": "pymysql not installed"}
    except Exception as e:
        return {"status": "failed", "message": str(e)}

def main():
    report = {
        "timestamp": datetime.now().isoformat(),
        "project_path": os.getcwd(),
        "results": []
    }

    for name, res in RESOURCES.items():
        print(f"Checking {name}...")
        if res["type"] == "API" and "OpenRouter" in name:
            result = check_openrouter(res)
        elif res["type"] == "Database" and "PostgreSQL" in name:
            result = check_postgresql(res)
        elif res["type"] == "Database" and "MySQL" in name:
            result = check_mysql(res)
        else:
            result = {"status": "failed", "message": "Unknown resource type"}
        
        result["name"] = name
        result["type"] = res["type"]
        result["critical"] = res["critical"]
        report["results"].append(result)

    with open("validation_results.json", "w") as f:
        json.dump(report, f, indent=2)
    
    print("Validation complete. Results saved to validation_results.json")

if __name__ == "__main__":
    main()
