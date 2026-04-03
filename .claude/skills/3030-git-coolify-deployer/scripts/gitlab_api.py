# -*- coding: utf-8 -*-
"""
GitLab API 封装模块
"""

import requests
from typing import Dict, Optional
from config import config


class GitLabAPI:
    """GitLab API 客户端"""
    
    def __init__(self, base_url: str = None, token: str = None):
        self.base_url = base_url or config.GITLAB_BASE_URL
        self.token = token or config.get_gitlab_token()
        self.headers = {
            "PRIVATE-TOKEN": self.token,
            "Content-Type": "application/json"
        }
    
    def _request(self, method: str, endpoint: str, **kwargs) -> Dict:
        """通用请求方法"""
        url = f"{self.base_url}/api/v4{endpoint}"
        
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
    
    def get(self, endpoint: str, params: Dict = None) -> Dict:
        """GET 请求"""
        return self._request("GET", endpoint, params=params)
    
    def post(self, endpoint: str, data: Dict = None) -> Dict:
        """POST 请求"""
        return self._request("POST", endpoint, json=data)
    
    def get_project_by_name(self, name: str) -> Optional[Dict]:
        """
        根据项目名称查找项目
        
        Args:
            name: 项目名称
        
        Returns:
            项目信息，如果未找到返回 None
        """
        params = {"search": name, "simple": True}
        projects = self.get("/projects", params=params)
        
        for project in projects:
            if project["name"] == name:
                return project
        
        return None
    
    def add_deploy_key(
        self,
        project_id: int,
        title: str,
        public_key: str,
        can_push: bool = False
    ) -> Dict:
        """
        添加 Deploy Key 到项目
        
        Args:
            project_id: 项目 ID
            title: Deploy Key 标题
            public_key: SSH 公钥
            can_push: 是否允许推送（默认 False，只读）
        
        Returns:
            Deploy Key 信息
        """
        data = {
            "title": title,
            "key": public_key,
            "can_push": can_push
        }
        
        return self.post(f"/projects/{project_id}/deploy_keys", data)
