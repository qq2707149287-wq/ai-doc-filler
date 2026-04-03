import os
import re
import sys
from pathlib import Path
from collections import defaultdict

def scan_resource_dicts(root_dir, found_vars):
    """
    Scans python scripts dynamically for resource definitions.
    found_vars: dict { key: { 'value': val, 'group': group_name } }
    """
    print(f"Scanning for Resource Dictionaries in {root_dir}...")
    
    # Regex to identify Context Headers: "Name": {
    re_context = re.compile(r'["\']([^"\']+)["\']\s*:\s*\{')
    
    # Regex for Key-Value: "key": "value" or "key": 123
    re_kv = re.compile(r'["\'](\w+)["\']\s*:\s*(?:["\']([^"\']+)["\']|(\d+))')
    
    target_pattern = "*validate*.py" 
    
    # Standardization Map (Aliases for cleaner prefixes)
    # This keeps it dynamic but standard-compliant
    PREFIX_ALIASES = {
        "POSTGRESQL_": "PG_", # Standard convention
        "OPENROUTER_API_": "OPENROUTER_", 
    }
    
    for p in Path(root_dir).rglob(target_pattern):
        if p.is_dir(): continue
        try:
            content = p.read_text(encoding='utf-8', errors='ignore')
            lines = content.splitlines()
            
            current_group = None
            current_prefix = None
            
            for line in lines:
                line = line.strip()
                
                # Context Start
                m_ctx = re_context.search(line)
                if m_ctx:
                    raw_group = m_ctx.group(1) # e.g. "PostgreSQL", "OpenRouter API"
                    current_group = raw_group
                    
                    # 1. Dynamic Prefix Generation
                    # "OpenRouter API" -> "OPENROUTER_API_"
                    dynamic_prefix = raw_group.upper().replace(" ", "_").replace("-", "_") + "_"
                    
                    # 2. Apply Alias (if matches)
                    current_prefix = PREFIX_ALIASES.get(dynamic_prefix, dynamic_prefix)
                    
                    continue
                
                # Context End
                if line.startswith("}") or line.startswith("},"):
                    current_group = None
                    continue
                
                # Entry
                if current_group:
                    m_kv = re_kv.search(line)
                    if m_kv:
                        key = m_kv.group(1) # e.g. "host"
                        val = m_kv.group(2) or m_kv.group(3)
                        
                        if not val: continue
                        if key in ["type", "critical"]: continue # Skip metadata
                        
                        # Generate Key
                        env_suffix = key.upper()
                        # specific fix: "user" -> "USERNAME" or "USER"
                        # Standardize commonly used keys
                        if key == "user": 
                             if "PG_" in current_prefix: env_suffix = "USERNAME" # Postgres often uses PGUSERNAME or PGUSER. User requested PG_USERNAME
                             elif "MYSQL_" in current_prefix: env_suffix = "USER" # MYSQL_USER
                             else: env_suffix = "USER"
                        if key == "database": env_suffix = "DATABASE"
                        if key == "api_key": env_suffix = "API_KEY"
                        
                        env_key = f"{current_prefix}{env_suffix}"
                        
                        found_vars[env_key] = {
                            'value': val,
                            'group': f"{current_group}" # Use raw name for grouping, simpler
                        }
                        
        except Exception as e:
            print(f"Error scanning {p}: {e}")
def scan_semantic_configs(root_dir, found_vars):
    """
    Scans markdown files for semantic configuration patterns.
    e.g. "模型名称：google/gemini-2.5-flash" -> GEMINI_MODEL
    """
    print(f"Scanning for Semantic Configs in {root_dir}...")
    
    # Regex for "Model: value" or "Model Name: value"
    # Group 1: Label, Group 2: Value
    re_model_def = re.compile(r'(?:[M|m]odel(?: [N|n]ame)?|模型(?:名称)?)[:：]\s*[`\'"]?([^`\'"\n]+)[`\'"]?')
    
    # Doc files only
    target_exts = {'.md'}
    
    for p in Path(root_dir).rglob("*"):
        if p.is_dir(): continue
        if p.suffix.lower() not in target_exts: continue
        if "本次项目使用的外部环境变量" in p.name: continue
        
        try:
            content = p.read_text(encoding='utf-8', errors='ignore')
            lines = content.splitlines()
            
            # Simple context window approach
            # Keep track of recent headers/lines to infer context
            recent_context = []
            
            for i, line in enumerate(lines):
                line = line.strip()
                if not line: continue
                
                # Update context
                recent_context.append(line)
                if len(recent_context) > 10: recent_context.pop(0)
                context_str = " ".join(recent_context).upper()
                
                m = re_model_def.search(line)
                if m:
                    val = m.group(1).strip()
                    if not val: continue
                    
                    # Inference Logic
                    env_key = "LLM_MODEL" # Default
                    group = "模型配置"
                    
                    if "GEMINI" in context_str or "GOOGLE" in val.upper():
                        env_key = "GEMINI_MODEL"
                        group = "GEMINI"
                    elif "CLAUDE" in context_str or "ANTHROPIC" in val.upper():
                        env_key = "CLAUDE_MODEL"
                        group = "CLAUDE"
                    elif "OPENAI" in context_str or "GPT" in val.upper():
                        env_key = "OPENAI_MODEL"
                        group = "OPENAI"
                    
                    # If explicitly described as specific service
                    if "执行者" in context_str or "EXECUTOR" in context_str:
                         # Keep specific keys if possible, but maybe alias?
                         pass

                    if env_key not in found_vars:
                         found_vars[env_key] = {
                             'value': val,
                             'group': group
                         }
        except Exception as e:
            print(f"Error semantic scanning {p}: {e}")

def extract_env_vars(root_dir):
    """
    Returns:
        env_files_vars: dict {key: value}
        found_vars: dict {key: {'value': v, 'group': g}}
    """
    env_files_vars = {}
    found_vars = {} # key -> info dict
    
    # 1. Scan .env
    # 1. Scan .env (DISABLED for Pre-Coding Phase)
    # print(f"Scanning .env files in {root_dir}...")
    # for p in Path(root_dir).rglob(".env*"):
    #     if p.is_dir(): continue
    #     try:
    #         content = p.read_text(encoding='utf-8', errors='ignore')
    #         for line in content.splitlines():
    #             line = line.strip()
    #             if not line or line.startswith('#'): continue
    #             if '=' in line:
    #                 k, v = line.split('=', 1)
    #                 if k.strip():
    #                     env_files_vars[k.strip()] = v.strip()
    #     except: pass

    # 2. Scan Resource Dicts (Dynamic)
    # 2. Scan Resource Dicts (Dynamic)
    scan_resource_dicts(root_dir, found_vars)

    # 3. Scan Semantic Configs (Docs)
    scan_semantic_configs(root_dir, found_vars)

    # 4. Scan Code & Docs (Regex)
    print(f"Scanning Code & Docs in {root_dir}...")
    re_assignment = re.compile(r'(?:export\s+)?\b([A-Z][A-Z0-9_]{2,})\s*=\s*([^#\s"\'`]+)')
    re_usage_code = re.compile(r'(?:process\.env\.|os\.getenv\([\'"]|os\.environ\.get\([\'"])([A-Z][A-Z0-9_]{2,})\b')
    
    IGNORED_KEYS = {
        'JSON', 'URL', 'HTTP', 'HTTPS', 'GET', 'POST', 'PUT', 'DELETE', 
        'TRUE', 'FALSE', 'NULL', 'NONE', 'API', 'KEY', 'TOKEN', 'HOST', 'PORT',
        'TODO', 'FIXME', 'NOTE', 'INFO', 'WARN', 'ERROR', 'DEBUG', 'CRITICAL',
        'COMPLETED', 'FAILED', 'STOPPED', 'PART', 'UUID', 'ID', 'XML', 'HTML',
        'UTF8', 'ASCII', 'UPPERCASE', 'LOWERCASE', 'FAQ', 'TWEAKCN', 'VT323',
        'LATEST', 'UTF', 'JAPANESE', 'ALGORITHM', 'RECOMMENDED_CONFIG',
        'FORMAT_PRIORITY', 'PYTHONDONTWRITEBYTECODE', 'PYTHONUNBUFFERED'
    }

    code_exts = {'.py', '.js', '.ts', '.jsx', '.tsx', '.go', '.java', '.php', '.sh'}
    # Restore doc_exts but match carefully
    doc_exts = {'.md', '.yaml', '.yml', '.json', '.toml', '.xml', '.ini'} 
    target_filenames = {'requirements.txt', 'package.json', 'go.mod', 'Dockerfile', 'Makefile', 'docker-compose.yml'}

    for p in Path(root_dir).rglob("*"):
        if p.is_dir(): continue
        if any(ignore in str(p) for ignore in ["node_modules", ".git", "venv", "__pycache__", "dist", "build"]): continue
        if p.name == "本次项目使用的外部环境变量.md": continue # Skip output file
        if any(ignore in str(p) for ignore in ["node_modules", ".git", "venv", "__pycache__", "dist", "build"]): continue
        
        ext = p.suffix.lower()
        fname = p.name
        try: content = p.read_text(encoding='utf-8', errors='ignore')
        except: continue
        
        matched_kv = []
        if fname in target_filenames or ext in doc_exts:
            for m in re_assignment.finditer(content):
                key = m.group(1)
                val = m.group(2).strip()
                if val.startswith('{') or val.startswith('['): continue
                matched_kv.append((key, val))
        elif ext in code_exts:
            for m in re_usage_code.finditer(content):
                matched_kv.append((m.group(1), ""))

        for k, v in matched_kv:
            if k in IGNORED_KEYS: continue
            if k not in found_vars: 
                prefix = k.split('_')[0] if '_' in k else "OTHER"
                if len(k) > 20 and '_' not in k: prefix = "OTHER"
                # If prefix maps to a known group, use it? For now use generic
                group_name = f"{prefix}" 
                found_vars[k] = {'value': v, 'group': group_name}
                
    return env_files_vars, found_vars

def is_placeholder(val):
    """
    Checks if a value is likely a placeholder.
    """
    if not val: return True
    val_lower = val.lower()
    placeholders = ["your_", "changeme", "example", "...", "xxxx", "replace_me", "_here"]
    if any(p in val_lower for p in placeholders): return True
    return False

def generate_markdown(env_files_vars, found_vars, output_path):
    all_keys = set(env_files_vars.keys()) | set(found_vars.keys())
    grouped = defaultdict(list)
    
    # Translation Map for Titles (User Preference)
    # This separates "Extraction Logic" from "Presentation Logic"
    TITLE_MAP = {
        "PostgreSQL": "业务数据库 (PostgreSQL)",
        "PG": "业务数据库 (PostgreSQL)",
        "MySQL": "认证数据库 (MySQL)",
        "MYSQL": "认证数据库 (MySQL)",
        "OpenRouter API": "OpenRouter 配置 (必需)",
        "OpenRouter": "OpenRouter 配置 (必需)",
        "OPENROUTER": "OpenRouter 配置 (必需)",
        "LDAP": "LDAP 认证配置",
        "Redis": "缓存配置 (Redis)",
        "REDIS": "缓存配置 (Redis)",
        "LLM": "模型配置",
        "Gemini": "Gemini 配置",
        "GEMINI": "Gemini 配置",
        "Claude": "Claude 配置",
        "CLAUDE": "Claude 配置",
        "OpenAI": "OpenAI 配置",
        "OPENAI": "OpenAI 配置",
        "APP": "应用配置",
    }
    
    for k in all_keys:
        val = ""
        # 1. Determine Value
        if k in env_files_vars:
            val = env_files_vars[k]
        
        info = found_vars.get(k, {})
        if not val and info.get('value'):
            val = info['value']
            
        # 2. Determine Group Title
        # Get raw group from extractor (e.g. "PostgreSQL", "APP")
        raw_group = info.get('group')
        if not raw_group:
             raw_group = k.split('_')[0]
             
        # Normalize for display
        # "PostgreSQL Configuration" -> "PostgreSQL"
        display_group_key = raw_group.replace(" Configuration", "")
        
        # Apply Translation or Fallback
        # Apply Translation or Fallback
        group_title = TITLE_MAP.get(display_group_key)
        if not group_title:
             # Fallback: Capitalize and append " 配置" if not present
             clean_key = display_group_key.replace("_", " ").title()
             if "配置" not in clean_key:
                 group_title = f"{clean_key} 配置"
             else:
                 group_title = clean_key
        # Handle fuzzy matches? e.g. "OPENAI" -> "OPENAI 配置"
             
        grouped[group_title].append((k, val))

    lines = []
    lines.append("# ==================== 附录: 环境变量说明 ====================")
    lines.append("# [已定义] : 文档中已明确指定此变量的值")
    lines.append("# [需配置] : 文档或代码中提及但未指定具体值（部署需补全）")
    lines.append("")
    lines.append("# 系统运行依赖以下环境变量，请在部署环境中配置：")
    lines.append("")
    
    # Custom Sort Order
    # 1. OpenRouter
    # 2. LLM/Model
    # 3. Databases (PG, MySQL)
    # 4. Others
    
    def sort_key(gname):
        if "OpenRouter" in gname: return "00"
        if "模型" in gname: return "01"
        if "业务数据库" in gname: return "02"
        if "认证数据库" in gname: return "03"
        if "应用" in gname: return "04"
        if "LDAP" in gname: return "05"
        if "OTHER" in gname: return "99"
        return "50" + gname

    sorted_groups = sorted(grouped.keys(), key=sort_key)
        
    for i, gname in enumerate(sorted_groups, 1):
        lines.append(f"# {i}. {gname}")
        for k, v in sorted(grouped[gname]):
            # Check if value exists AND is not a placeholder
            real_val_exists = v and not is_placeholder(v)
            status = "[已定义]" if real_val_exists else "[需配置]" 
            if v: lines.append(f"# {status} {k}={v}")
            else: lines.append(f"# {status} {k}=")
        lines.append("")
        lines.append("")

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines))
        
    print(f"Generated report at: {output_path}")

if __name__ == "__main__":
    root = os.getcwd()
    if len(sys.argv) > 1:
        root = sys.argv[1]
    env, doc = extract_env_vars(root)
    out = Path(root) / "本次项目使用的外部环境变量.md"
    generate_markdown(env, doc, str(out))
