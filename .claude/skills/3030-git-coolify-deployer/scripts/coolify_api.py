# -*- coding: utf-8 -*-
"""
Coolify API 封装模块
"""

import requests
from typing import Dict, List, Optional, Any
from config import config


class CoolifyAPI:
    """Coolify API 客户端"""
    
    def __init__(self, base_url: str = None, token: str = None):
        self.base_url = base_url or config.COOLIFY_BASE_URL
        self.token = token or config.get_coolify_token()
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    def _request(self, method: str, endpoint: str, **kwargs) -> Dict:
        """通用请求方法"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = requests.request(
                method,
                url,
                headers=self.headers,
                **kwargs
            )
            response.raise_for_status()
            return response.json() if response.text else {}
        except requests.exceptions.HTTPError as e:
            e.response_text = response.text
            raise
    
    def get(self, endpoint: str, params: Dict = None) -> Any:
        """GET 请求"""
        return self._request("GET", endpoint, params=params)
    
    def post(self, endpoint: str, data: Dict = None) -> Dict:
        """POST 请求"""
        return self._request("POST", endpoint, json=data)
    
    def list_applications(self) -> List[Dict]:
        """获取所有应用列表"""
        return self.get("/applications")
    
    def find_app_by_repo(self, repo_url: str) -> Optional[Dict]:
        """
        根据 Git 仓库 URL 查找应用
        
        Args:
            repo_url: Git 仓库 SSH URL，如 git@git.52dzhp.com:username/repo.git
        
        Returns:
            应用信息字典，如果未找到返回 None
        """
        apps = self.list_applications()
        
        for app in apps:
            if app.get("git_repository") == repo_url:
                return app
        
        return None
    
    def create_deploy_key(self, name: str, description: str = "") -> Dict:
        """
        创建 SSH Deploy Key
        
        Args:
            name: Deploy Key 名称
            description: 描述
        
        Returns:
            包含 uuid, public_key, private_key 的字典
        """
        data = {
            "name": name,
            "description": description or f"Auto-generated for {name}",
            "private_key_type": "ed25519"
        }
        
        return self.post("/security/keys", data)
    
    
    def find_project_by_name(self, name: str) -> Optional[Dict]:
        """
        根据项目名称查找 Project
        
        Args:
            name: 项目名称
        
        Returns:
            项目信息字典，如果未找到返回 None
        """
        try:
            projects = self.get("/projects")
            
            for project in projects:
                if project.get("name") == name:
                    return project
            
            return None
        except Exception:
            return None
    
    def create_project(self, name: str, description: str = "") -> Dict:
        """
        创建 Coolify Project
        
        Args:
            name: 项目名称
            description: 项目描述
        
        Returns:
            项目信息，包含 uuid
        """
        data = {
            "name": name,
            "description": description or "Auto-created by Skill 3030"
        }
        
        return self.post("/projects", data)
    
    def create_application(
        self,
        server_uuid: str,
        project_uuid: str,
        git_repository: str,
        git_branch: str,
        deploy_key_uuid: str,
        build_pack: str = "dockerfile",
        ports_exposes: str = "3000",
        environment_variables: List[Dict] = None,
        name: str = None
    ) -> Dict:
        """
        创建应用（使用 Deploy Key）
        
        Args:
            server_uuid: 服务器 UUID
            project_uuid: 项目 UUID
            git_repository: Git 仓库 SSH URL
            git_branch: Git 分支
            deploy_key_uuid: Deploy Key UUID
            build_pack: 构建方式（默认 dockerfile）
            ports_exposes: 暴露端口
            environment_variables: 环境变量列表 [{"key": "KEY", "value": "VALUE"}]
            name: 应用名称（可选）
        
        Returns:
            应用信息，包含 uuid
        """
        data = {
            "server_uuid": server_uuid,
            "project_uuid": project_uuid,
            "environment_name": "production",
            "git_repository": git_repository,
            "git_branch": git_branch,
            "build_pack": build_pack,
            "ports_exposes": ports_exposes,
            "private_key_uuid": deploy_key_uuid,
        }
        
        if name:
            data["name"] = name
        
        # 注意：environment_variables 需要在应用创建后通过其他 API 设置
        # if environment_variables:
        #     data["environment_variables"] = environment_variables
        
        if deploy_key_uuid:
            data["private_key_uuid"] = deploy_key_uuid
            # Use specific endpoint for private repos with deploy key
            return self.post("/applications/private-deploy-key", data)
        
        return self.post("/applications/public", data)

    def update_application(self, app_uuid: str, **kwargs) -> Dict:
        """
        更新应用配置
        
        Args:
            app_uuid: 应用 UUID
            **kwargs: 要更新的字段，如 domains, environment_variables 等
        
        Returns:
            更新后的应用信息
        """
        return self._request("PATCH", f"/applications/{app_uuid}", json=kwargs)
    
    def trigger_deploy(self, app_uuid: str, force: bool = True) -> Dict:
        """
        触发部署
        
        Args:
            app_uuid: 应用 UUID
            force: 是否强制重建（清除缓存）
        
        Returns:
            部署任务信息
        """
        params = {"uuid": app_uuid}
        if force:
            params["force"] = "true"
        
        response = self.get("/deploy", params=params)
        
        # Handle response format: {'deployments': [{'deployment_uuid': '...'}]}
        if isinstance(response, dict) and "deployments" in response and response["deployments"]:
            deployment = response["deployments"][0]
            # Map deployment_uuid to uuid for compatibility
            if "deployment_uuid" in deployment:
                deployment["uuid"] = deployment["deployment_uuid"]
            return deployment
            
        return response
    
    def get_deployment_status(self, deployment_uuid: str) -> Dict:
        """
        查询部署状态

        Args:
            deployment_uuid: 部署任务 UUID

        Returns:
            部署状态信息
        """
        return self.get(f"/deployments/{deployment_uuid}")

    def get_deployment_logs(self, deployment_uuid: str, app_uuid: str = None) -> str:
        """
        获取部署构建日志

        Args:
            deployment_uuid: 部署任务 UUID（优先使用，对应构建阶段日志）
            app_uuid: 应用 UUID（降级使用，对应运行时日志）

        Returns:
            日志文本
        """
        # 主路径：部署构建日志（构建阶段可用，不依赖应用是否运行）
        if deployment_uuid:
            try:
                response = self.get(f"/deployments/{deployment_uuid}/logs")
                if isinstance(response, dict):
                    logs = response.get("logs", "") or response.get("output", "")
                    if logs:
                        return logs
                elif isinstance(response, str) and response:
                    return response
            except Exception:
                pass

        # 降级：应用运行时日志（应用启动后可用）
        if app_uuid:
            try:
                response = self.get(f"/applications/{app_uuid}/logs")
                if isinstance(response, dict):
                    return response.get("logs", "") or response.get("output", "") or str(response)
                elif isinstance(response, str):
                    return response
            except Exception:
                pass

        return "[暂时无法获取日志，请稍后重试]\n"
