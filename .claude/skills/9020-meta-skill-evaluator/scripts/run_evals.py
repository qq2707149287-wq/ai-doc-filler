#!/usr/bin/env python3
"""
运行 Skill 评估测试（并行执行 with-skill 和 baseline 版本）

Usage:
    python run_evals.py --eval-file evals/evals.json
    python run_evals.py --eval-file evals/evals.json --parallel
    python run_evals.py --eval-file evals/evals.json --iterations 3
"""

import argparse
import json
import re
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any


def get_temp_dir(skill_name="9020-meta-skill-evaluator"):
    """获取临时文件目录路径"""
    current = Path.cwd()
    while current != current.parent:
        if (current / ".git").exists() or (current / "skills").exists():
            return current / ".skills_temp" / skill_name
        current = current.parent
    return Path.cwd() / ".skills_temp" / skill_name


def validate_assertion(output: str, assertion: Dict[str, Any], metadata: Dict[str, Any]) -> Dict[str, Any]:
    """验证单个断言"""
    assertion_type = assertion.get("type")
    value = assertion.get("value")
    description = assertion.get("description", "")

    result = {
        "type": assertion_type,
        "description": description,
        "passed": False,
        "message": ""
    }

    try:
        if assertion_type == "contains":
            result["passed"] = value in output
            result["message"] = f"输出{'包含' if result['passed'] else '不包含'} '{value}'"

        elif assertion_type == "not_contains":
            result["passed"] = value not in output
            result["message"] = f"输出{'不包含' if result['passed'] else '包含'} '{value}'"

        elif assertion_type == "regex":
            result["passed"] = bool(re.search(value, output))
            result["message"] = f"输出{'匹配' if result['passed'] else '不匹配'} 正则 '{value}'"

        elif assertion_type == "length_gt":
            result["passed"] = len(output) > int(value)
            result["message"] = f"输出长度 {len(output)} {'大于' if result['passed'] else '不大于'} {value}"

        elif assertion_type == "response_time_lt":
            response_time = metadata.get("response_time", 0)
            result["passed"] = response_time < float(value)
            result["message"] = f"响应时间 {response_time:.2f}s {'小于' if result['passed'] else '不小于'} {value}s"

        else:
            result["message"] = f"未知断言类型: {assertion_type}"

    except Exception as e:
        result["message"] = f"断言验证出错: {str(e)}"

    return result


def run_test_case(test_case: Dict[str, Any], with_skill: bool = True) -> Dict[str, Any]:
    """运行单个测试用例（模拟执行）"""
    prompt = test_case["prompt"]

    print(f"\n{'='*60}")
    print(f"模式: {'With-Skill' if with_skill else 'Baseline'}")
    print(f"Prompt: {prompt}")
    print(f"{'='*60}\n")

    # 模拟执行（实际应调用 Claude API 或子进程）
    start_time = time.time()

    # TODO: 这里应该实际调用 Claude
    # 当前为占位符，实际使用时需要集成 Claude API
    simulated_output = f"""
[模拟输出 - {'With-Skill' if with_skill else 'Baseline'} 模式]

这是针对 prompt "{prompt}" 的模拟响应。

实际使用时，此处应该是：
1. 启动 Claude 会话（with-skill 或 baseline）
2. 发送 prompt
3. 获取完整响应
4. 记录元数据（时间、Token 等）

请参考 Anthropic API 文档实现真实的评估执行。
"""

    end_time = time.time()
    response_time = end_time - start_time

    # 运行断言
    assertions = test_case.get("assertions", [])
    metadata = {
        "response_time": response_time,
        "timestamp": datetime.now().isoformat()
    }

    assertion_results = [
        validate_assertion(simulated_output, assertion, metadata)
        for assertion in assertions
    ]

    all_passed = all(r["passed"] for r in assertion_results) if assertion_results else None

    return {
        "test_id": test_case["id"],
        "prompt": prompt,
        "output": simulated_output,
        "with_skill": with_skill,
        "response_time": response_time,
        "assertions": assertion_results,
        "all_assertions_passed": all_passed,
        "timestamp": metadata["timestamp"]
    }


def run_evaluations(eval_file: Path, parallel: bool = False, iterations: int = 1) -> List[Dict[str, Any]]:
    """运行完整评估"""
    with open(eval_file, 'r', encoding='utf-8') as f:
        eval_data = json.load(f)

    skill_name = eval_data["skill_name"]
    test_cases = eval_data["test_cases"]

    print(f"\n🚀 开始评估 Skill: {skill_name}")
    print(f"测试用例数量: {len(test_cases)}")
    print(f"运行模式: {'并行 (With-Skill + Baseline)' if parallel else 'With-Skill 模式'}")
    print(f"迭代次数: {iterations}")

    all_results = []

    for iteration in range(iterations):
        print(f"\n{'='*80}")
        print(f"迭代 {iteration + 1}/{iterations}")
        print(f"{'='*80}")

        for test_case in test_cases:
            # With-Skill 版本
            with_skill_result = run_test_case(test_case, with_skill=True)
            all_results.append(with_skill_result)

            # Baseline 版本（如果启用并行）
            if parallel:
                baseline_result = run_test_case(test_case, with_skill=False)
                all_results.append(baseline_result)

    return all_results


def save_results(results: List[Dict[str, Any]], output_dir: Path):
    """保存评估结果"""
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_dir / f"eval_results_{timestamp}.json"

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n✅ 评估结果已保存: {output_file}")
    return output_file


def print_summary(results: List[Dict[str, Any]]):
    """打印评估摘要"""
    with_skill_results = [r for r in results if r["with_skill"]]
    baseline_results = [r for r in results if not r["with_skill"]]

    print(f"\n{'='*80}")
    print("评估摘要")
    print(f"{'='*80}")

    # With-Skill 摘要
    if with_skill_results:
        passed = sum(1 for r in with_skill_results if r["all_assertions_passed"])
        total = len(with_skill_results)
        avg_time = sum(r["response_time"] for r in with_skill_results) / total

        print(f"\n[With-Skill 模式]")
        print(f"  通过率: {passed}/{total} ({passed/total*100:.1f}%)")
        print(f"  平均响应时间: {avg_time:.2f}s")

    # Baseline 摘要
    if baseline_results:
        passed = sum(1 for r in baseline_results if r["all_assertions_passed"])
        total = len(baseline_results)
        avg_time = sum(r["response_time"] for r in baseline_results) / total

        print(f"\n[Baseline 模式]")
        print(f"  通过率: {passed}/{total} ({passed/total*100:.1f}%)")
        print(f"  平均响应时间: {avg_time:.2f}s")


def main():
    parser = argparse.ArgumentParser(description="运行 Skill 评估测试")
    parser.add_argument(
        "--eval-file",
        required=True,
        help="评估文件路径（JSON 格式）"
    )
    parser.add_argument(
        "--parallel",
        action="store_true",
        help="并行运行 with-skill 和 baseline 版本"
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=1,
        help="每个测试用例的运行次数（默认: 1）"
    )

    args = parser.parse_args()

    eval_file = Path(args.eval_file)
    if not eval_file.exists():
        print(f"❌ 错误: 评估文件不存在: {eval_file}")
        return

    # 运行评估
    results = run_evaluations(eval_file, args.parallel, args.iterations)

    # 保存结果
    temp_dir = get_temp_dir()
    results_dir = temp_dir / "results"
    output_file = save_results(results, results_dir)

    # 打印摘要
    print_summary(results)

    print(f"\n后续步骤:")
    print(f"1. 查看详细结果: cat {output_file}")
    print(f"2. 生成 HTML 报告: python scripts/generate_review.py --results-dir {results_dir}")


if __name__ == "__main__":
    main()
