#!/usr/bin/env python3
"""
优化 Skill description 以提升触发准确性

Usage:
    python optimize_description.py --skill-name 4040-ui-standalone-prototyper
    python optimize_description.py --skill-name 4040-ui-standalone-prototyper --iterations 5
"""

import argparse
import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime


def get_temp_dir(skill_name="9020-meta-skill-evaluator"):
    """获取临时文件目录路径"""
    current = Path.cwd()
    while current != current.parent:
        if (current / ".git").exists() or (current / "skills").exists():
            return current / ".skills_temp" / skill_name
        current = current.parent
    return Path.cwd() / ".skills_temp" / skill_name


def find_skill_md(skill_name: str) -> Path:
    """查找 Skill 的 SKILL.md 文件"""
    current = Path.cwd()

    # 在 skills/ 目录查找
    skills_dir = None
    while current != current.parent:
        if (current / "skills").exists():
            skills_dir = current / "skills"
            break
        current = current.parent

    if not skills_dir:
        raise FileNotFoundError("未找到 skills 目录")

    skill_path = skills_dir / skill_name / "SKILL.md"

    if not skill_path.exists():
        raise FileNotFoundError(f"未找到 Skill: {skill_path}")

    return skill_path


def read_current_description(skill_md_path: Path) -> str:
    """读取当前 Skill description"""
    with open(skill_md_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 提取 YAML frontmatter 中的 description
    import re
    match = re.search(r'description:\s*(.+?)(?:\n---|\n[a-z]+:)', content, re.DOTALL)

    if match:
        return match.group(1).strip()
    else:
        return ""


def generate_trigger_test_queries(skill_name: str) -> List[Dict[str, Any]]:
    """生成触发测试查询（应该触发 + 不应该触发）"""
    # 这里应该由 Claude 基于 Skill 功能生成
    # 当前为占位符示例

    test_queries = {
        "should_trigger": [
            f"[TODO: 生成 10 个应该触发 {skill_name} 的查询]",
            "示例：生成一个登录页面原型",
            "示例：帮我做一个仪表板 UI",
        ],
        "should_not_trigger": [
            f"[TODO: 生成 10 个不应该触发 {skill_name} 的查询]",
            "示例：读取这个 HTML 文件",
            "示例：部署这个网站到服务器",
        ]
    }

    return test_queries


def test_description_performance(
    skill_name: str,
    description: str,
    test_queries: Dict[str, List[str]]
) -> Dict[str, Any]:
    """测试 description 的触发性能"""
    # TODO: 实际应该调用 Claude API 测试触发
    # 当前为模拟实现

    results = {
        "description": description,
        "should_trigger_success": 0,
        "should_trigger_total": len(test_queries["should_trigger"]),
        "should_not_trigger_success": 0,
        "should_not_trigger_total": len(test_queries["should_not_trigger"]),
        "false_positives": [],
        "false_negatives": []
    }

    print(f"\n测试 description 性能...")
    print(f"Description: {description[:100]}...")

    # 模拟测试
    # 实际使用时，应该为每个查询调用 Claude API，检查是否触发了目标 Skill

    results["should_trigger_success"] = results["should_trigger_total"] - 1  # 模拟
    results["should_not_trigger_success"] = results["should_not_trigger_total"] - 1  # 模拟

    # 计算得分
    total_tests = results["should_trigger_total"] + results["should_not_trigger_total"]
    total_success = results["should_trigger_success"] + results["should_not_trigger_success"]
    results["accuracy"] = total_success / total_tests if total_tests > 0 else 0

    return results


def generate_improved_descriptions(
    current_description: str,
    test_results: Dict[str, Any],
    iterations: int
) -> List[str]:
    """基于测试结果生成改进的 description 候选"""
    # TODO: 这里应该由 Claude 基于误触发和漏触发分析生成改进版本
    # 当前为占位符

    candidates = [
        "[TODO: Claude 生成的改进版本 1 - 基于误触发分析]",
        "[TODO: Claude 生成的改进版本 2 - 基于漏触发分析]",
        "[TODO: Claude 生成的改进版本 3 - 简化版]",
        "[TODO: Claude 生成的改进版本 4 - 扩展版]",
        "[TODO: Claude 生成的改进版本 5 - 混合优化]",
    ]

    return candidates[:iterations]


def optimize_skill_description(skill_name: str, max_iterations: int = 5):
    """执行完整的 description 优化流程"""
    print(f"\n🚀 开始优化 Skill: {skill_name}")

    # 1. 读取当前 description
    skill_md_path = find_skill_md(skill_name)
    current_description = read_current_description(skill_md_path)

    print(f"✅ 当前 description:")
    print(f"   {current_description}\n")

    # 2. 生成触发测试查询
    print("📝 生成触发测试查询...")
    test_queries = generate_trigger_test_queries(skill_name)

    # 保存测试查询
    temp_dir = get_temp_dir()
    temp_dir.mkdir(parents=True, exist_ok=True)

    queries_file = temp_dir / f"trigger_queries_{skill_name}.json"
    with open(queries_file, 'w', encoding='utf-8') as f:
        json.dump(test_queries, f, ensure_ascii=False, indent=2)

    print(f"✅ 触发测试查询已保存: {queries_file}")

    # 3. 测试当前 description
    print("\n🔬 测试当前 description 性能...")
    baseline_results = test_description_performance(skill_name, current_description, test_queries)

    print(f"   准确率: {baseline_results['accuracy']*100:.1f}%")
    print(f"   应触发成功: {baseline_results['should_trigger_success']}/{baseline_results['should_trigger_total']}")
    print(f"   不应触发成功: {baseline_results['should_not_trigger_success']}/{baseline_results['should_not_trigger_total']}")

    # 4. 生成改进候选
    print(f"\n🎯 生成 {max_iterations} 个改进候选...")
    candidates = generate_improved_descriptions(current_description, baseline_results, max_iterations)

    # 5. 测试每个候选
    candidate_results = []

    for i, candidate in enumerate(candidates, 1):
        print(f"\n测试候选 {i}/{len(candidates)}...")
        result = test_description_performance(skill_name, candidate, test_queries)
        result["candidate_id"] = i
        candidate_results.append(result)

        print(f"   准确率: {result['accuracy']*100:.1f}%")

    # 6. 选择最佳候选
    best_candidate = max(candidate_results, key=lambda x: x["accuracy"])

    print(f"\n{'='*80}")
    print("优化结果")
    print(f"{'='*80}")
    print(f"\n原始准确率: {baseline_results['accuracy']*100:.1f}%")
    print(f"最佳准确率: {best_candidate['accuracy']*100:.1f}%")
    print(f"改进幅度: {(best_candidate['accuracy'] - baseline_results['accuracy'])*100:+.1f}%")

    print(f"\n推荐 Description (候选 {best_candidate['candidate_id']}):")
    print(f"{best_candidate['description']}")

    # 7. 保存优化报告
    report = {
        "skill_name": skill_name,
        "original_description": current_description,
        "baseline_performance": baseline_results,
        "candidates": candidate_results,
        "best_candidate": best_candidate,
        "timestamp": datetime.now().isoformat()
    }

    report_file = temp_dir / f"optimization_report_{skill_name}.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"\n✅ 优化报告已保存: {report_file}")

    print(f"\n后续步骤:")
    print(f"1. 查看完整报告: cat {report_file}")
    print(f"2. 更新 SKILL.md: 将推荐的 description 复制到 {skill_md_path}")
    print(f"3. 验证改进效果: 运行评估测试")


def main():
    parser = argparse.ArgumentParser(description="优化 Skill description 触发准确性")
    parser.add_argument(
        "--skill-name",
        required=True,
        help="要优化的 Skill 名称（如 4040-ui-standalone-prototyper）"
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=5,
        help="生成候选 description 的数量（默认: 5）"
    )

    args = parser.parse_args()

    try:
        optimize_skill_description(args.skill_name, args.iterations)
    except FileNotFoundError as e:
        print(f"❌ 错误: {e}")
    except Exception as e:
        print(f"❌ 优化失败: {e}")


if __name__ == "__main__":
    main()
