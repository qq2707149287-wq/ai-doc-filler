#!/usr/bin/env python3
"""
2030-tool-log-analyzer 的示例辅助脚本

此脚本演示了处理临时文件的标准方式。
"""
import sys
from pathlib import Path

def get_temp_dir():
    """
    获取此 Skill 的标准临时目录。
    路径: [项目根目录]/.skills_temp/2030-tool-log-analyzer/
    """
    # 根据脚本位置推导项目根目录
    # 结构: skills/2030-tool-log-analyzer/scripts/script.py
    # 所以我们向上 3 级以到达项目根目录
    try:
        script_path = Path(__file__).resolve()
        # skills/2030-tool-log-analyzer/scripts/script.py -> 项目根目录
        project_root = script_path.parents[3]
    except IndexError:
        # 用于测试或非标准结构的回退
        project_root = Path.cwd()

    temp_dir = project_root / ".skills_temp" / "2030-tool-log-analyzer"
    temp_dir.mkdir(parents=True, exist_ok=True)
    return temp_dir

def main():
    try:
        temp_dir = get_temp_dir()
        print(f"✅ 临时目录已准备就绪: {temp_dir}")
        
        # 待办: 在此处添加你的实际脚本逻辑
        # 写入临时文件的示例:
        # temp_file = temp_dir / "output.json"
        # temp_file.write_text("{}")
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
