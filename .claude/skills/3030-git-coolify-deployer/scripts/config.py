# -*- coding: utf-8 -*-
"""
Coolify & GitLab 配置管理模块
配置包含硬编码敏感信息 (User Requested)
"""

import os
import subprocess
from pathlib import Path
from typing import Optional


class Config:
    """动态配置管理器"""
    
    # Coolify 配置
    COOLIFY_BASE_URL = os.getenv(
        "COOLIFY_URL",
        "http://ai.frp.52dzhp.com:8000/api/v1"
    )
    
    # GitLab 配置（复用 Skill 3010）
    GITLAB_BASE_URL = "https://git.52dzhp.com"
    
    # 默认部署配置
    DEFAULT_SERVER_NAME = "demo.test52dzhp.com"
    DEFAULT_SERVER_UUID = "i8gcwgckggsk8w0scsso8ogs"
    DEFAULT_BUILD_PACK = "dockerfile"
    DEFAULT_PORT = "3000"
    
    @staticmethod
    def get_coolify_token() -> str:
        """
        获取 Coolify API Token
        直接使用硬编码 Token (User Requested)
        """
        return os.getenv("COOLIFY_TOKEN", "YOUR_COOLIFY_TOKEN_HERE")
    
    @staticmethod
    def get_gitlab_token() -> str:
        """
        获取 GitLab Token（只读权限）
        直接使用硬编码 Token (User Requested)
        """
        return os.getenv("GITLAB_READ_TOKEN", os.getenv("GITLAB_TOKEN", "YOUR_GITLAB_READ_TOKEN_HERE"))
    
    @staticmethod
    def get_current_branch() -> str:
        """
        动态检测当前 Git 分支
        """
        try:
            result = subprocess.run(
                ["git", "branch", "--show-current"],
                capture_output=True,
                text=True,
                check=True
            )
            branch = result.stdout.strip()
            return branch if branch else "main"
        except subprocess.CalledProcessError:
            print("警告：无法检测 Git 分支，使用默认值 'main'")
            return "main"
    
    @staticmethod
    def detect_port_from_dockerfile(dockerfile_path: str = "Dockerfile") -> str:
        """
        从 Dockerfile 自动检测端口
        """
        try:
            with open(dockerfile_path, "r") as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("EXPOSE"):
                        # 支持格式: EXPOSE 3000 或 EXPOSE 3000/tcp
                        port = line.split()[1].split("/")[0]
                        return port
        except Exception as e:
            print(f"警告：无法从 Dockerfile 检测端口: {e}")
        
        return Config.DEFAULT_PORT
    
    @staticmethod
    def get_server_uuid(server_name: Optional[str] = None) -> str:
        """
        根据服务器名称获取 UUID
        支持动态查询所有可用服务器
        
        Args:
            server_name: 服务器名称，如 demo.test52dzhp.com
        
        Returns:
            服务器 UUID
        """
        # 未指定服务器，使用默认
        if not server_name:
            return Config.DEFAULT_SERVER_UUID
        
        # 指定的就是默认服务器，直接返回
        if server_name == Config.DEFAULT_SERVER_NAME:
            return Config.DEFAULT_SERVER_UUID
        
        # 动态查询其他服务器
        try:
            # 延迟导入避免循环依赖
            import sys
            import os
            current_dir = os.path.dirname(__file__)
            if current_dir not in sys.path:
                sys.path.insert(0, current_dir)
            
            from coolify_api import CoolifyAPI
            
            coolify = CoolifyAPI()
            servers = coolify.get("/servers")
            
            # 查找匹配的服务器
            for server in servers:
                if server.get("name") == server_name:
                    print(f"✅ 找到服务器: {server_name} (UUID: {server['uuid'][:8]}...)")
                    return server["uuid"]
            
            # 未找到，显示可用服务器列表
            print(f"⚠️  未找到服务器: {server_name}")
            print("\n可用服务器列表：")
            for server in servers:
                status = "✅" if server.get("is_usable") else "❌"
                print(f"  {status} {server.get('name')} (IP: {server.get('ip')})")
            
            print(f"\n回退到默认服务器: {Config.DEFAULT_SERVER_NAME}")
            return Config.DEFAULT_SERVER_UUID
        
        except Exception as e:
            print(f"⚠️  查询服务器列表失败: {e}")
            print(f"   回退到默认服务器: {Config.DEFAULT_SERVER_NAME}")
            return Config.DEFAULT_SERVER_UUID


# 全局配置实例
config = Config()
