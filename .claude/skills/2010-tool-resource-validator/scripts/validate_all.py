import os
import httpx
import psycopg2
import pymysql
from ldap3 import Server, Connection, ALL
import json

def validate_postgres():
    print("Checking PostgreSQL...")
    try:
        conn = psycopg2.connect(
            host="pgm-bp1eroug7460f20vro.pg.rds.aliyuncs.com",
            port=5432,
            database="suggestion_collection_system",
            user="suggestion_collection_system2",
            password="1_52Dzhp",
            connect_timeout=10
        )
        cur = conn.cursor()
        cur.execute("SELECT 1")
        print("PostgreSQL: OK")
        return {"status": "ok"}
    except Exception as e:
        print(f"PostgreSQL: Failed - {e}")
        return {"status": "failed", "message": str(e)}

def validate_mysql():
    print("Checking MySQL...")
    try:
        conn = pymysql.connect(
            host="sh-cdb-o2k81s6i.sql.tencentcdb.com",
            port=58502,
            database="bnep_base",
            user="read_user",
            password="@Bnep9728_",
            connect_timeout=10
        )
        print("MySQL: OK")
        return {"status": "ok"}
    except Exception as e:
        print(f"MySQL: Failed - {e}")
        return {"status": "failed", "message": str(e)}

def validate_ldap():
    print("Checking LDAP...")
    try:
        server = Server('ldap.52dzhp.com', port=389, get_info=ALL, connect_timeout=10)
        conn = Connection(server, 'cn=admin,dc=52dzhp,dc=com', '1allforone', auto_bind=True)
        print("LDAP: OK")
        return {"status": "ok"}
    except Exception as e:
        print(f"LDAP: Failed - {e}")
        return {"status": "failed", "message": str(e)}

def validate_openrouter():
    print("Checking OpenRouter...")
    url = "https://openrouter.ai/api/v1/models"
    headers = {"Authorization": "Bearer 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"}
    try:
        with httpx.Client(timeout=15) as client:
            response = client.get(url, headers=headers)
            if response.status_code == 200:
                print("OpenRouter: OK")
                return {"status": "ok", "http_status": 200}
            else:
                print(f"OpenRouter: Failed - HTTP {response.status_code}")
                return {"status": "failed", "http_status": response.status_code, "body": response.text[:100]}
    except Exception as e:
        print(f"OpenRouter: Failed - {e}")
        return {"status": "failed", "message": str(e)}

if __name__ == "__main__":
    results = {
        "postgresql": validate_postgres(),
        "mysql": validate_mysql(),
        "ldap": validate_ldap(),
        "openrouter": validate_openrouter()
    }
    
    # Ensure temporary directory exists
    temp_dir = os.path.join(".skills_temp", "2010-tool-resource-validator")
    if not os.path.exists(temp_dir):
        os.makedirs(temp_dir)
        
    with open(os.path.join(temp_dir, "validation_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    
    print("\nValidation Summary saved to .skills_temp/2010-tool-resource-validator/validation_results.json")
