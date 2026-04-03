#!/usr/bin/env python3
"""
创建 Skill 评估文件模板

Usage:
    python create_eval.py --skill-name 4040-ui-standalone-prototyper
    python create_eval.py --skill-name 4040-ui-standalone-prototyper --output custom_eval.json
"""

import argparse
import json
import os
from pathlib import Path


def get_temp_dir(skill_name="9020-meta-skill-evaluator"):
    """获取临时文件目录路径"""
    # 向上查找项目根目录
    current = Path.cwd()
    while current != current.parent:
        if (current / ".git").exists() or (current / "skills").exists():
            return current / ".skills_temp" / skill_name
        current = current.parent

    # 如果找不到，使用当前目录
    return Path.cwd() / ".skills_temp" / skill_name


def create_eval_template(skill_name: str, output_path: str = None):
    """创建评估文件模板"""

    template = {
        "skill_name": skill_name,
        "version": "1.0",
        "test_cases": [
            {
                "id": "test_01",
                "prompt": f"[TODO: 编写真实的用户请求，触发 {skill_name}]",
                "expected_triggers": True,
                "assertions": [
                    {
                        "type": "contains",
                        "value": "[TODO: 期望输出包含的关键字]",
                        "description": "包含关键输出"
                    }
                ],
                "notes": "这是示例测试用例，请根据实际场景修改"
            },
            {
                "id": "test_02",
                "prompt": f"[TODO: 编写第二个测试场景]",
                "expected_triggers": True,
                "assertions": [],
                "notes": "初始阶段可以不添加断言，运行后再补充"
            }
        ],
        "metadata": {
            "created_by": "9020-meta-skill-evaluator",
            "description": f"评估 {skill_name} 的测试用例集"
        }
    }

    # 确定输出路径
    if output_path is None:
        temp_dir = get_temp_dir()
        temp_dir.mkdir(parents=True, exist_ok=True)
        output_path = temp_dir / "evals" / "evals.json"
    else:
        output_path = Path(output_path)

    # 创建目录
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # 写入文件
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(template, f, ensure_ascii=False, indent=2)

    print(f"✅ 已创建评估文件: {output_path}")
    print(f"\n后续步骤:")
    print(f"1. 编辑 {output_path}，填写真实测试用例")
    print(f"2. 运行评估: python scripts/run_evals.py --eval-file {output_path}")
    print(f"3. 根据输出补充断言")

    return output_path


def main():
    parser = argparse.ArgumentParser(description="创建 Skill 评估文件模板")
    parser.add_argument(
        "--skill-name",
        required=True,
        help="要评估的 Skill 名称（如 4040-ui-standalone-prototyper）"
    )
    parser.add_argument(
        "--output",
        help="输出文件路径（默认: .skills_temp/9020-meta-skill-evaluator/evals/evals.json）"
    )

    args = parser.parse_args()
    create_eval_template(args.skill_name, args.output)


if __name__ == "__main__":
    main()
