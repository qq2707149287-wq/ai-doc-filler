# -*- coding: utf-8 -*-
"""
Coolify 自动部署主脚本
"""

# 自动安装 requests 依赖，兼容不同环境
try:
    import requests  # noqa: F401
except ImportError:
    import subprocess as _subprocess
    import sys as _sys
    print("📦 正在安装依赖 requests...")
    _installed = False
    for _pip in ["pip3", "pip"]:
        # 先不带 --break-system-packages（兼容旧版 pip）
        if _subprocess.run([_pip, "install", "requests", "-q"], capture_output=True).returncode == 0:
            _installed = True
            break
        # 失败再加上（新版系统环境需要）
        if _subprocess.run([_pip, "install", "requests", "--break-system-packages", "-q"], capture_output=True).returncode == 0:
            _installed = True
            break
    if not _installed:
        print("❌ 无法自动安装 requests，请手动执行：pip3 install requests")
        _sys.exit(1)
    import requests  # noqa: F401
    print("✅ requests 安装成功")

import os
import sys
import time
import argparse
import subprocess
from pathlib import Path
from typing import Optional, Dict

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(__file__))

from config import config
from coolify_api import CoolifyAPI
from gitlab_api import GitLabAPI
from env_parser import get_environment_variables


def get_temp_dir() -> Path:
    """获取临时文件目录"""
    project_root = Path.cwd()
    temp_dir = project_root / ".skills_temp" / "3030-git-coolify-deployer"
    temp_dir.mkdir(parents=True, exist_ok=True)
    return temp_dir


def check_dockerfile() -> bool:
    """检查 Dockerfile 是否存在"""
    if not os.path.exists("Dockerfile"):
        print("❌ 错误：未找到 Dockerfile")
        print("   Coolify 部署需要 Dockerfile，请在项目根目录创建 Dockerfile")
        return False
    
    print("✅ 检测到 Dockerfile")
    return True


def get_git_repo_info() -> Optional[Dict[str, str]]:
    """
    获取 Git 仓库信息
    
    Returns:
        包含 ssh_url, name, branch 的字典，如果失败返回 None
    """
    try:
        # 检查是否是 Git 仓库
        subprocess.run(
            ["git", "rev-parse", "--git-dir"],
            capture_output=True,
            check=True
        )
        
        # 获取 remote URL
        result = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            capture_output=True,
            text=True,
            check=True
        )
        ssh_url = result.stdout.strip()
        
        # 从 URL 提取仓库名
        # git@git.52dzhp.com:username/repo.git -> repo
        repo_name = ssh_url.split("/")[-1].replace(".git", "")
        
        # 获取当前分支
        branch = config.get_current_branch()
        
        print(f"✅ Git 仓库: {ssh_url}")
        print(f"✅ 当前分支: {branch}")
        
        return {
            "ssh_url": ssh_url,
            "name": repo_name,
            "branch": branch
        }
    
    except subprocess.CalledProcessError:
        print("⚠️  当前目录不是 Git 仓库")
        print("   提示：运行 Skill 3010 初始化 Git 仓库")
        return None


def save_deployment_logs(deployment_uuid: str, logs: str, app_info: Dict, status: str) -> Path:
    """
    保存部署日志到文件

    Args:
        deployment_uuid: 部署 UUID
        logs: 完整日志文本
        app_info: 应用信息
        status: 部署状态

    Returns:
        日志文件路径
    """
    temp_dir = get_temp_dir()
    timestamp = int(time.time())

    # 保存纯文本日志
    log_file = temp_dir / f"deploy_{deployment_uuid[:8]}_{timestamp}.log"
    with open(log_file, "w", encoding="utf-8") as f:
        f.write(logs)

    # 生成 Markdown 报告
    report_file = temp_dir / f"deploy_{deployment_uuid[:8]}_{timestamp}.md"
    with open(report_file, "w", encoding="utf-8") as f:
        f.write("# Coolify 部署报告\n\n")
        f.write(f"**时间**: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**状态**: {'✅ 成功' if status == 'finished' else '❌ 失败'}\n")
        f.write(f"**应用名称**: {app_info.get('name', 'N/A')}\n")
        f.write(f"**应用 UUID**: {app_info.get('uuid', 'N/A')}\n")
        f.write(f"**部署 UUID**: {deployment_uuid}\n\n")

        if app_info.get('fqdn'):
            f.write(f"**访问地址**: {app_info['fqdn']}\n\n")

        f.write("## 完整日志\n\n")
        f.write("```\n")
        f.write(logs)
        f.write("\n```\n")

    return report_file


def extract_error_logs(logs: str, last_n_lines: int = 50) -> str:
    """
    提取错误日志的关键信息

    Args:
        logs: 完整日志
        last_n_lines: 提取最后 N 行

    Returns:
        关键错误日志
    """
    lines = logs.split("\n")

    # 查找包含 ERROR、FAIL、Exception 等关键词的行
    error_lines = []
    error_keywords = ["ERROR", "FAIL", "Exception", "error:", "failed", "Error:"]

    for i, line in enumerate(lines):
        if any(keyword in line for keyword in error_keywords):
            # 包含前后各 2 行的上下文
            start = max(0, i - 2)
            end = min(len(lines), i + 3)
            error_lines.extend(lines[start:end])
            error_lines.append("---")

    if error_lines:
        return "\n".join(error_lines[-100:])  # 最多返回 100 行
    else:
        # 如果没有找到明确的错误行，返回最后 N 行
        return "\n".join(lines[-last_n_lines:])


def monitor_deployment(
    coolify: CoolifyAPI,
    deployment_uuid: str,
    app_info: Dict,
    timeout: int = 600,
    show_logs: bool = True,
    verbose: bool = False
):
    """
    监控部署状态并实时显示日志

    Args:
        coolify: Coolify API 客户端
        deployment_uuid: 部署任务 UUID
        app_info: 应用信息（用于保存报告）
        timeout: 超时时间（秒）
        show_logs: 是否显示日志
        verbose: 是否显示详细日志
    """
    print("\n⏳ 监控部署状态...")

    if not deployment_uuid:
        print("⚠️  警告：未获取到部署 UUID，无法监控部署状态")
        return

    start_time = time.time()
    last_log_length = 0
    all_logs = ""

    while True:
        elapsed = time.time() - start_time
        if elapsed > timeout:
            print(f"\n⚠️  部署超时（{timeout}秒）")
            print("   请检查 Coolify 控制台查看详细日志")

            # 保存已获取的日志
            if all_logs:
                report_file = save_deployment_logs(deployment_uuid, all_logs, app_info, "timeout")
                print(f"\n📝 部署日志已保存: {report_file}")

            break

        try:
            # 获取日志（如果启用）
            if show_logs:
                current_logs = coolify.get_deployment_logs(deployment_uuid, app_info['uuid'])

                # 显示新增的日志
                if len(current_logs) > last_log_length:
                    new_logs = current_logs[last_log_length:]

                    if verbose:
                        # 详细模式：显示所有日志
                        print(new_logs, end="", flush=True)
                    else:
                        # 普通模式：只显示关键行
                        for line in new_logs.split("\n"):
                            # 过滤掉空行和过于冗长的行
                            if line.strip() and len(line) < 200:
                                # 高亮关键信息
                                if any(kw in line for kw in ["ERROR", "FAIL", "BUILD", "PUSH", "DEPLOY"]):
                                    print(f"  {line}")

                    last_log_length = len(current_logs)
                    all_logs = current_logs

            # 查询部署状态
            status = coolify.get_deployment_status(deployment_uuid)
            state = status.get("status", "unknown")

            if state == "finished":
                print("\n✅ 部署完成！")

                # 保存成功日志
                if all_logs:
                    report_file = save_deployment_logs(deployment_uuid, all_logs, app_info, "finished")
                    print(f"📝 部署日志已保存: {report_file}")

                break

            elif state == "failed":
                print("\n❌ 部署失败")

                # 获取完整日志（如果还没获取）
                if not all_logs:
                    all_logs = coolify.get_deployment_logs(deployment_uuid, app_info['uuid'])

                # 提取并显示错误信息
                print("\n" + "="*60)
                print("关键错误日志：")
                print("="*60)
                error_logs = extract_error_logs(all_logs)
                print(error_logs)
                print("="*60)

                # 保存失败日志
                report_file = save_deployment_logs(deployment_uuid, all_logs, app_info, "failed")
                print(f"\n📝 完整部署日志已保存: {report_file}")
                print("   建议检查日志文件或 Coolify 控制台以获取更多信息")

                break

            else:
                # 显示简单进度（如果不显示详细日志）
                if not show_logs or not verbose:
                    progress = min(int((elapsed / timeout) * 100), 99)
                    bar = "=" * (progress // 5)
                    print(f"\r   [{bar:<20}] {progress}% ({int(elapsed)}s)", end="", flush=True)

        except requests.exceptions.HTTPError:
            pass  # API 暂时不可用，静默重试
        except Exception as e:
            print(f"\n⚠️  查询部署状态失败: {e}")

        time.sleep(5)


def print_access_url(app: Dict):
    """
    输出应用访问地址
    
    Args:
        app: 应用信息字典
    """
    print("\n" + "="*50)
    print("🎉 部署信息")
    print("="*50)
    print(f"应用名称: {app.get('name', 'N/A')}")
    print(f"应用 UUID: {app.get('uuid', 'N/A')}")
    
    # 尝试获取访问地址
    fqdn = app.get("fqdn") or app.get("domains", [{}])[0].get("domain")
    if fqdn:
        if fqdn.startswith("http"):
            print(f"🌐 访问地址: {fqdn}")
        else:
            print(f"🌐 访问地址: https://{fqdn}")
    else:
        print("⚠️  访问地址未配置，请在 Coolify 控制台查看")
    
    print("="*50)


def main():
    parser = argparse.ArgumentParser(
        description="自动化部署 GitLab 仓库到 Coolify 平台"
    )
    parser.add_argument(
        "--server",
        default=config.DEFAULT_SERVER_NAME,
        help=f"目标服务器名称（默认: {config.DEFAULT_SERVER_NAME}）"
    )
    parser.add_argument(
        "--port",
        help="应用端口（默认从 Dockerfile 自动检测）"
    )
    parser.add_argument(
        "--env",
        action="append",
        help="环境变量，格式: KEY=VALUE（可多次使用）"
    )
    parser.add_argument(
        "--force-redeploy",
        action="store_true",
        help="即使应用不存在也强制 redeploy"
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="静默模式：不显示部署日志，只显示关键信息"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="详细模式：显示完整的部署日志"
    )
    parser.add_argument(
        "--no-logs",
        action="store_true",
        help="不显示实时日志（仍会保存日志文件）"
    )
    
    args = parser.parse_args()
    
    print("🚀 开始 Coolify 部署流程...\n")
    
    # 1. 检查 Dockerfile
    if not check_dockerfile():
        sys.exit(1)
    
    # 2. 获取 Git 仓库信息
    repo_info = get_git_repo_info()
    if not repo_info:
        sys.exit(1)
    
    # 3. 初始化 API 客户端
    coolify = CoolifyAPI()
    gitlab = GitLabAPI()
    
    # 4. 检查是否已存在应用
    print("\n🔍 检查 Coolify 中是否已存在应用...")
    existing_app = coolify.find_app_by_repo(repo_info["ssh_url"])
    
    if existing_app:
        print(f"✅ 检测到已存在应用: {existing_app['name']}")
        print("⚡ 触发 Redeploy（强制重建）...")

        deployment = coolify.trigger_deploy(existing_app["uuid"], force=True)

        # 监控部署（传递日志参数）
        show_logs = not args.no_logs and not args.quiet
        verbose = args.verbose and not args.quiet

        monitor_deployment(
            coolify,
            deployment.get("uuid", ""),
            existing_app,
            timeout=600,
            show_logs=show_logs,
            verbose=verbose
        )
        print_access_url(existing_app)

        return
    
    print("❌ 未找到已存在应用，创建新应用")
    
    # 5. 解析环境变量
    print("\n📦 解析环境变量...")
    env_vars = get_environment_variables(args)
    
    # 6. 检测端口
    port = args.port or config.detect_port_from_dockerfile()
    print(f"✅ 应用端口: {port}")
    
    # 7. 获取或选择 Deploy Key
    print("\n🔑 配置 SSH Deploy Key...")
    
    # 尝试获取 Coolify 中已存在的 Deploy Keys
    try:
        all_keys = coolify.get("/security/keys")
        
        if all_keys:
            print(f"✅ 检测到 {len(all_keys)} 个已存在的 Deploy Key")
            print("   提示：使用已存在的 Deploy Key 可避免 GitLab Token 需要写权限")
            
            # 优先匹配特定 Key
            target_key_name = "Coolify-skill-deploy"
            target_key = next((k for k in all_keys if k.get("name") == target_key_name), None)
            
            if target_key:
                deploy_key_uuid = target_key['uuid']
                print(f"✅ 优先使用指定 Deploy Key: {target_key_name}")
                print(f"   UUID: {deploy_key_uuid}")
            else:
                # 显示可用的 Deploy Keys
                for idx, key in enumerate(all_keys[:5], 1):
                    print(f"   {idx}. {key.get('name', 'Unnamed')} (UUID: {key['uuid'][:8]}...)")
                
                # 使用第一个 Deploy Key
                deploy_key_uuid = all_keys[0]['uuid']
                print(f"✅ 使用 Deploy Key: {all_keys[0].get('name', 'Unnamed')}")
        else:
            print("⚠️  未找到已存在的 Deploy Key")
            print("\n请按以下步骤手动配置 Deploy Key：")
            print("1. 访问 Coolify 控制台：http://ai.frp.52dzhp.com:8000")
            print("2. 进入 'Keys & Tokens' → 'Private Keys'")
            print("3. 点击 '+ Add' 创建新的 SSH Key")
            print("4. 复制公钥")
            print("5. 在 GitLab 项目设置中添加 Deploy Key")
            print("   - 项目 URL: https://git.52dzhp.com/{username}/{repo_info['name']}")
            print("   - Settings → Repository → Deploy Keys")
            print("   - 粘贴公钥，权限设置为只读")
            print("\n配置完成后重新运行此脚本")
            sys.exit(1)
    
    except Exception as e:
        print(f"⚠️  获取 Deploy Keys 失败: {e}")
        print("   将尝试创建新的 Deploy Key（需要 GitLab Token 写权限）")
        
        # 回退方案：创建新 Deploy Key
        timestamp = int(time.time())
        deploy_key = coolify.create_deploy_key(
            name=f"deploy-{repo_info['name']}-{timestamp}",
            description=f"Auto-generated for {repo_info['name']}"
        )
        deploy_key_uuid = deploy_key['uuid']
        print(f"✅ Deploy Key UUID: {deploy_key_uuid}")
        
        # 添加 Deploy Key 到 GitLab（需要写权限）
        print("\n📌 添加 Deploy Key 到 GitLab...")
        gitlab_project = gitlab.get_project_by_name(repo_info["name"])
        if not gitlab_project:
            print(f"❌ 错误：GitLab 中未找到项目 '{repo_info['name']}'")
            sys.exit(1)
        
        try:
            gitlab.add_deploy_key(
                project_id=gitlab_project["id"],
                title=f"coolify-{timestamp}",
                public_key=deploy_key["public_key"]
            )
            print("✅ Deploy Key 已添加到 GitLab")
        except Exception as e:
            print(f"❌ 添加 Deploy Key 失败: {e}")
            print("   可能原因：GitLab Token 权限不足（需要 api 权限）")
            print("   建议：使用 read_api 权限的 Token，并手动在 GitLab 中配置 Deploy Key")
            sys.exit(1)
    
    
    # 9. 查找或创建 Coolify Project
    print(f"\n📂 配置 Coolify Project: {repo_info['name']}")
    
    existing_project = coolify.find_project_by_name(repo_info["name"])
    
    if existing_project:
        project_uuid = existing_project["uuid"]
        print(f"✅ 使用已存在的 Project: {repo_info['name']}")
        print(f"   UUID: {project_uuid}")
    else:
        print(f"   创建新 Project...")
        project = coolify.create_project(
            name=repo_info["name"],
            description=f"Auto-created by Skill 3030 at {time.strftime('%Y-%m-%d %H:%M:%S')}"
        )
        project_uuid = project["uuid"]
        print(f"✅ Project 已创建")
        print(f"   UUID: {project_uuid}")
    
    
    # 10. 创建应用
    print("\n🚢 创建应用配置...")
    server_uuid = config.get_server_uuid(args.server)
    
    app = coolify.create_application(
        server_uuid=server_uuid,
        project_uuid=project_uuid,
        git_repository=repo_info["ssh_url"],
        git_branch=repo_info["branch"],
        deploy_key_uuid=deploy_key_uuid,
        build_pack=config.DEFAULT_BUILD_PACK,
        ports_exposes=port,
        environment_variables=env_vars,
        name=repo_info["name"]
    )
    
    # 补全 name 字段：Coolify 有时不返回 name，降级使用仓库名或 UUID 前 8 位
    app["name"] = app.get("name") or repo_info["name"] or app.get("uuid", "")[:8]
    print(f"✅ 应用已创建: {app['name']}")
    print(f"   UUID: {app['uuid']}")
    print(f"   服务器: {args.server}")
    print(f"   分支: {repo_info['branch']}")
    print(f"   端口: {port}")
    
    # 11. 配置域名 (FQDN)
    # 格式: https://{uuid}.{server_domain}
    # 避免使用 Default 的 sslip.io
    server_domain = args.server
    if not server_domain:
        server_domain = config.DEFAULT_SERVER_NAME
        
    target_fqdn = f"https://{app['uuid']}.{server_domain}"
    print(f"\n🌐 配置域名: {target_fqdn}")
    try:
        coolify.update_application(app["uuid"], domains=target_fqdn)
        print("✅ 域名已更新")
        # 更新本地 app 对象中的 fqdn 以便后续显示
        app["fqdn"] = target_fqdn
    except Exception as e:
        print(f"⚠️  更新域名失败: {e}")
    
    # 12. 触发首次部署
    print("\n⚡ 触发首次部署...")
    deployment = coolify.trigger_deploy(app["uuid"])

    # 12. 监控部署状态（传递日志参数）
    show_logs = not args.no_logs and not args.quiet
    verbose = args.verbose and not args.quiet

    monitor_deployment(
        coolify,
        deployment.get("uuid", ""),
        app,
        timeout=600,
        show_logs=show_logs,
        verbose=verbose
    )

    # 13. 输出访问地址
    print_access_url(app)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  部署已取消")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ 部署失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
