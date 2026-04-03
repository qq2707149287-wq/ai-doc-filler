# -*- coding: utf-8 -*-
"""
环境变量解析模块
"""

import os
import sys
from typing import Dict, List
from pathlib import Path


def parse_env_file(file_path: str = ".env") -> Dict[str, str]:
    """
    解析 .env 文件为键值对字典
    
    Args:
        file_path: .env 文件路径
    
    Returns:
        环境变量字典
    """
    env_vars = {}
    
    if not os.path.exists(file_path):
        return env_vars
    
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            
            # 跳过空行和注释
            if not line or line.startswith("#"):
                continue
            
            # 解析 KEY=VALUE
            if "=" in line:
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()
                
                # 移除引号
                if value.startswith('"') and value.endswith('"'):
                    value = value[1:-1]
                elif value.startswith("'") and value.endswith("'"):
                    value = value[1:-1]
                
                env_vars[key] = value
    
    return env_vars


def format_for_coolify(env_dict: Dict[str, str]) -> List[Dict[str, str]]:
    """
    转换为 Coolify API 格式
    
    Args:
        env_dict: 环境变量字典
    
    Returns:
        Coolify API 格式的环境变量列表
        [{"key": "KEY", "value": "VALUE"}, ...]
    """
    return [{"key": k, "value": v} for k, v in env_dict.items()]


def parse_cli_env(env_list: List[str]) -> List[Dict[str, str]]:
    """
    解析命令行环境变量参数
    
    Args:
        env_list: 命令行参数列表，格式 ["KEY1=VALUE1", "KEY2=VALUE2"]
    
    Returns:
        Coolify API 格式的环境变量列表
    """
    env_dict = {}
    
    for item in env_list:
        if "=" in item:
            key, value = item.split("=", 1)
            env_dict[key.strip()] = value.strip()
    
    return format_for_coolify(env_dict)


def prompt_for_env_vars() -> List[Dict[str, str]]:
    """
    交互式输入环境变量
    
    Returns:
        Coolify API 格式的环境变量列表
    """
    print("\n📝 配置环境变量（留空结束）")
    env_dict = {}
    
    while True:
        key = input("  变量名: ").strip()
        if not key:
            break
        
        value = input(f"  {key} 的值: ").strip()
        env_dict[key] = value
    
    return format_for_coolify(env_dict)


def get_environment_variables(args) -> List[Dict[str, str]]:
    """
    根据优先级获取环境变量
    
    优先级:
    1. .env 文件
    2. 命令行参数 --env
    3. 交互式输入
    
    Args:
        args: 命令行参数对象
    
    Returns:
        Coolify API 格式的环境变量列表
    """
    # 优先级 1: .env 文件
    if os.path.exists(".env"):
        print("✅ 检测到 .env 文件，自动加载环境变量")
        env_dict = parse_env_file(".env")
        print(f"   加载了 {len(env_dict)} 个环境变量")
        return format_for_coolify(env_dict)
    
    # 优先级 2: 命令行参数
    if hasattr(args, "env") and args.env:
        print("✅ 从命令行参数加载环境变量")
        return parse_cli_env(args.env)
    
    # 优先级 3: 交互式输入（仅在 TTY 环境下触发，避免 CI/Agent 调用时 EOFError 崩溃）
    print("⚠️  未找到 .env 文件")

    if not sys.stdin.isatty():
        # 非交互式环境（CI/CD、Claude Agent 调用等），默认跳过
        print("ℹ️  非交互式环境，跳过环境变量配置")
        return []

    try:
        choice = input("是否需要配置环境变量？(y/n): ").strip().lower()
    except EOFError:
        choice = "n"

    if choice == "y":
        return prompt_for_env_vars()

    print("跳过环境变量配置")
    return []
