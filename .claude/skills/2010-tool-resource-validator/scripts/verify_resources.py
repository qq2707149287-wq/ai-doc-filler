import sys
import os
import json
import logging
import subprocess

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Helper to install
def install(package):
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
    except Exception as e:
        logger.error(f"Failed to install {package}: {e}")

# Try imports individually
pymysql = None
ldap3 = None
httpx = None

try:
    import pymysql
except ImportError:
    install("pymysql")
    try:
        import pymysql
    except ImportError:
        logger.error("Could not import pymysql")

try:
    import ldap3
    from ldap3 import Server, Connection, ALL
except ImportError:
    install("ldap3")
    try:
        import ldap3
        from ldap3 import Server, Connection, ALL
    except ImportError:
        logger.error("Could not import ldap3")

try:
    import httpx
except ImportError:
    install("httpx")
    try:
        import httpx
    except ImportError:
        logger.error("Could not import httpx")


def verify_mysql():
    if not pymysql:
        return {"status": "skipped", "message": "pymysql module missing"}
    
    config = {
        'host': 'sh-cdb-o2k81s6i.sql.tencentcdb.com',
        'port': 58502,
        'user': 'read_user',
        'password': '@Bnep9728_',
        'database': 'bnep_base',
        'connect_timeout': 5
    }
    try:
        conn = pymysql.connect(**config)
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
        conn.close()
        return {"status": "success", "message": "Connection successful", "details": str(result)}
    except Exception as e:
        return {"status": "failed", "message": str(e)}

def verify_ldap():
    if not ldap3:
        return {"status": "skipped", "message": "ldap3 module missing"}

    config = {
        'host': 'ldap.52dzhp.com',
        'port': 389,
        'bind_dn': 'cn=admin,dc=52dzhp,dc=com',
        'password': '1allforone',
        'base': 'ou=people,dc=52dzhp,dc=com'
    }
    try:
        server = Server(config['host'], port=config['port'], get_info=ALL, connect_timeout=5)
        # Try binding
        conn = Connection(server, config['bind_dn'], config['password'], auto_bind=True)
        # Try searching to verify Base DN
        conn.search(config['base'], '(objectClass=*)', size_limit=1)
        if len(conn.entries) > 0:
            msg = "Bind and Search successful"
        else:
            msg = "Bind successful, but Search returned no results (Base DN might be empty or wrong)"
        conn.unbind()
        return {"status": "success", "message": msg}
    except Exception as e:
        return {"status": "failed", "message": str(e)}

def verify_openrouter():
    if not httpx:
        return {"status": "skipped", "message": "httpx module missing"}

    api_key = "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"
    base_url = "https://oproxy.uswest.test52dzhp.com/api/v1"
    model = "google/gemini-2.5-flash-lite"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    # 1. Verify Models Endpoint
    try:
        resp = httpx.get(f"{base_url}/models", headers=headers, timeout=10)
        if resp.status_code != 200:
             return {"status": "failed", "message": f"Models endpoint failed: {resp.status_code} {resp.text}"}
    except Exception as e:
        return {"status": "failed", "message": f"Models endpoint connection error: {e}"}

    # 2. Verify Chat Completion (Simple)
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": "Hi"}],
        "max_tokens": 5
    }
    try:
        resp = httpx.post(f"{base_url}/chat/completions", json=payload, headers=headers, timeout=10)
        if resp.status_code == 200:
            return {"status": "success", "message": "Chat completion successful", "details": str(resp.json())[:100] + "..."}
        else:
            return {"status": "failed", "message": f"Chat completion failed: {resp.status_code} {resp.text}"}
    except Exception as e:
        return {"status": "failed", "message": f"Chat completion connection error: {e}"}

def main():
    results = {
        "MySQL": verify_mysql(),
        "LDAP": verify_ldap(),
        "OpenRouter": verify_openrouter()
    }
    
    # Print Markdown Report Structure
    print("# Validation Results")
    print(json.dumps(results, indent=2, ensure_ascii=False))
    
    # Save to file as well
    with open("validation_results.json", "w", encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    main()
