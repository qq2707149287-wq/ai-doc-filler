# -*- coding: utf-8 -*-
import os
import sys
import subprocess
import requests
import json
import argparse
import re
from pathlib import Path

# Configuration
GITHUB_API_URL = "https://api.github.com"


try:
    import config
except ImportError:
    config = None

def setup_token_interactive():
    print("\n" + "="*60)
    print("错误：未找到 GITHUB_TOKEN。")
    print("="*60)
    print("请按照以下步骤获取您的 GitHub 访问令牌：")
    print("1. 登录 https://github.com")
    print("2. 点击右上角头像 -> Settings")
    print("3. 在左侧菜单底部选择 'Developer settings'")
    print("4. 选择 'Personal access tokens' -> 'Tokens (classic)'")
    print("5. 点击 'Generate new token (classic)'")
    print("6. 勾选 'repo' 权限（包含所有子权限）")
    print("7. 复制生成的令牌\n")

    token = input("请输入通过上述步骤获取的 GitHub Token: ").strip()
    if not token:
        print("错误：Token 不能为空。")
        sys.exit(1)

    bashrc_path = Path.home() / ".bashrc"
    try:
        if bashrc_path.exists():
            content = bashrc_path.read_text(encoding="utf-8")
        else:
            content = ""

        # 幂等更新：检查是否已存在导出语句
        export_stmt = f'export GITHUB_TOKEN="{token}"'
        pattern = r'^export\s+GITHUB_TOKEN=.*$'

        if re.search(pattern, content, re.MULTILINE):
            # 替换现有行
            new_content = re.sub(pattern, export_stmt, content, flags=re.MULTILINE)
            print("已更新 .bashrc 中的现有 GITHUB_TOKEN 配置。")
        else:
            # 追加新行
            if content and not content.endswith('\n'):
                content += '\n'
            new_content = content + f'\n{export_stmt}\n'
            print("已将 GITHUB_TOKEN 添加到 .bashrc。")

        bashrc_path.write_text(new_content, encoding="utf-8")

        # 在当前会话设置环境变量
        os.environ["GITHUB_TOKEN"] = token

        print("\n" + "="*60)
        print("设置成功！")
        print("请在终端执行以下命令使配置生效，然后重新运行此 Skill：")
        print(f"\n    source {bashrc_path}\n")
        print("或者关闭当前终端并在新终端中重新运行。")
        print("="*60)
        sys.exit(0)

    except Exception as e:
        print(f"写入 .bashrc 失败: {e}")
        print(f"请手动执行: echo '{export_stmt}' >> ~/.bashrc")
        sys.exit(1)

def get_token():
    """
    Retrieves the GitHub token from:
    1. config.py (optional, if manually set)
    2. Environment variable GITHUB_TOKEN
    3. Interactive setup (fallback)
    """
    # 1. Config file (Optional)
    if config and hasattr(config, "GITHUB_TOKEN") and config.GITHUB_TOKEN:
        return config.GITHUB_TOKEN.strip()

    # 2. Env var
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        return token.strip()

    # 3. Interactive Setup
    setup_token_interactive()


def get_github_username(token):
    """Get the authenticated user's GitHub username."""
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }
    response = requests.get(f"{GITHUB_API_URL}/user", headers=headers)
    response.raise_for_status()
    return response.json()["login"]


def check_git_installed():
    try:
        subprocess.run(["git", "--version"], stdout=subprocess.DEVNULL, check=True)
    except FileNotFoundError:
        print("Error: Git is not installed or not in PATH.")
        sys.exit(1)

def get_project_name(cwd):
    return os.path.basename(cwd)

def create_github_repo(token, name, description, is_private=True):
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }
    data = {
        "name": name,
        "description": description,
        "private": is_private,
        "auto_init": False  # We handle the initial commit locally
    }

    visibility = "私有" if is_private else "公开"
    print(f"正在 GitHub 上创建{visibility}仓库 '{name}'...")
    try:
        response = requests.post(f"{GITHUB_API_URL}/user/repos", headers=headers, json=data)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        print(f"创建仓库出错: {e}")
        if response.status_code == 422:
            error_data = response.json()
            errors = error_data.get("errors", [])
            for err in errors:
                if err.get("message") == "name already exists on this account":
                    print("仓库已存在，尝试获取现有仓库信息...")
                    username = get_github_username(token)
                    get_resp = requests.get(
                        f"{GITHUB_API_URL}/repos/{username}/{name}",
                        headers=headers
                    )
                    if get_resp.ok:
                        return get_resp.json()
        print(response.text)
        sys.exit(1)

def generate_gitignore(cwd):
    gitignore_path = os.path.join(cwd, ".gitignore")
    template_path = os.path.join(os.path.dirname(__file__), "gitignore_template.txt")

    try:
        with open(template_path, "r", encoding="utf-8") as f:
            template_content = f.read()
    except Exception as e:
        print(f"Warning: Could not read gitignore_template.txt: {e}")
        # Fallback to a minimal secure version if template is missing
        template_content = "# Minimal Fallback\n.docx\n.agent/\n.env\n__pycache__/\nnode_modules/\n"

    # Check existing
    if os.path.exists(gitignore_path):
        print(".gitignore 已存在，检查是否包含必要条目...")
        with open(gitignore_path, "r", encoding="utf-8") as f:
            existing_content = f.read()

        # Only append .agent if absolutely missing
        with open(gitignore_path, "a", encoding="utf-8") as f:
            if ".agent/" not in existing_content and ".agent" not in existing_content:
                f.write("\n# Agent System\n.agent/\n")
                print("已追加 .agent/ 到 .gitignore")
            if ".gitmodules" not in existing_content:
                f.write(".gitmodules\n")
                print("已追加 .gitmodules 到 .gitignore")
        return

    # Generate new from template
    print("根据模板生成 .gitignore...")
    with open(gitignore_path, "w", encoding="utf-8") as f:
        f.write(template_content)
    print("已生成 .gitignore。")

def init_git_repo(cwd, ssh_url):
    # 1. git init
    if not os.path.exists(os.path.join(cwd, ".git")):
        subprocess.run(["git", "init", "-b", "main"], cwd=cwd, check=True)
        print("已初始化本地 Git 仓库。")

    # 2. Generate .gitignore if needed
    generate_gitignore(cwd)

    # 2.1 Safety: Ensure .agent and .gitmodules are strictly untracked
    for item in [".agent", ".gitmodules"]:
        if os.path.exists(os.path.join(cwd, item)):
            try:
                tracked = subprocess.run(["git", "ls-files", item], cwd=cwd, capture_output=True, text=True).stdout.strip()
                if tracked:
                    print(f"检测到 {item} 在 git 索引中，移除追踪（保留本地文件）...")
                    subprocess.run(["git", "rm", "-r", "--cached", item], cwd=cwd, check=False)
            except Exception as e:
                print(f"Warning: 无法确保 {item} 未被追踪: {e}")

    # 3. Add files and commit (if clean)
    status = subprocess.run(["git", "status", "--porcelain"], cwd=cwd, capture_output=True, text=True)
    if status.stdout.strip():  # If there are changes
        subprocess.run(["git", "add", "."], cwd=cwd, check=True)
        subprocess.run(["git", "commit", "-m", "Initial commit"], cwd=cwd, check=False)
        print("已创建初始提交。")

    # 4. Add remote
    try:
        subprocess.run(["git", "remote", "add", "origin", ssh_url], cwd=cwd, check=True, stderr=subprocess.DEVNULL)
        print(f"已添加远程仓库 origin: {ssh_url}")
    except subprocess.CalledProcessError:
        print("远程 'origin' 已存在，更新 URL...")
        subprocess.run(["git", "remote", "set-url", "origin", ssh_url], cwd=cwd, check=True)

    # 5. Push
    print("推送代码到 GitHub...")
    try:
        subprocess.run(["git", "push", "-u", "origin", "main"], cwd=cwd, check=True)
        print("代码已成功推送到 GitHub！")
    except subprocess.CalledProcessError as e:
        print(f"推送失败: {e}")
        print("请检查 SSH 密钥配置或网络连接。")

def main():
    parser = argparse.ArgumentParser(description="在 GitHub 上初始化 Git 仓库并推送代码")
    parser.add_argument("--name", help="仓库名称（默认为当前文件夹名称）")
    parser.add_argument("--desc", default="", help="仓库描述")
    parser.add_argument("--public", action="store_true", help="创建公开仓库（默认为私有）")
    args = parser.parse_args()

    cwd = os.getcwd()
    check_git_installed()

    token = get_token()
    if not token:
        print("错误：未提供 Token。")
        sys.exit(1)

    repo_name = args.name if args.name else get_project_name(cwd)
    is_private = not args.public

    repo_data = create_github_repo(token, repo_name, args.desc, is_private)

    if repo_data:
        # GitHub SSH URL format: git@github.com:{username}/{repo}.git
        username = repo_data.get("owner", {}).get("login", "")
        repo_name_from_api = repo_data.get("name", repo_name)
        ssh_url = repo_data.get("ssh_url") or f"git@github.com:{username}/{repo_name_from_api}.git"

        if ssh_url:
            init_git_repo(cwd, ssh_url)
            print(f"\n✨ 仓库地址: {repo_data.get('html_url', '')}")
        else:
            print("错误：无法从响应中获取 SSH URL。")
    else:
        print("无法确认远程仓库存在。")

if __name__ == "__main__":
    main()
