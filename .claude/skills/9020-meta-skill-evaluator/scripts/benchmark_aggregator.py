#!/usr/bin/env python3
"""
聚合多次评估运行的性能基准数据

Usage:
    python benchmark_aggregator.py --results-dir .skills_temp/9020-meta-skill-evaluator/results/
    python benchmark_aggregator.py --results-dir results/ --output benchmark_report.json
"""

import argparse
import json
import statistics
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime


def load_all_results(results_dir: Path) -> List[Dict[str, Any]]:
    """加载所有评估结果文件"""
    all_results = []

    for result_file in results_dir.glob("eval_results_*.json"):
        with open(result_file, 'r', encoding='utf-8') as f:
            results = json.load(f)
            all_results.extend(results)

    return all_results


def aggregate_by_test_id(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """按测试 ID 聚合结果"""
    test_groups = {}

    for result in results:
        test_id = result["test_id"]
        with_skill = result["with_skill"]
        key = f"{test_id}_{'with_skill' if with_skill else 'baseline'}"

        if key not in test_groups:
            test_groups[key] = []

        test_groups[key].append(result)

    return test_groups


def calculate_statistics(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """计算统计指标"""
    if not results:
        return {}

    response_times = [r["response_time"] for r in results]
    passed_count = sum(1 for r in results if r.get("all_assertions_passed"))
    total_count = len(results)

    stats = {
        "total_runs": total_count,
        "passed_runs": passed_count,
        "success_rate": passed_count / total_count if total_count > 0 else 0,
        "response_time": {
            "mean": statistics.mean(response_times),
            "median": statistics.median(response_times),
            "min": min(response_times),
            "max": max(response_times),
        }
    }

    # 方差分析（如果有多次运行）
    if len(response_times) > 1:
        stats["response_time"]["stdev"] = statistics.stdev(response_times)
        stats["response_time"]["variance"] = statistics.variance(response_times)

        # 变异系数（CV = stdev / mean）
        cv = stats["response_time"]["stdev"] / stats["response_time"]["mean"]
        stats["response_time"]["coefficient_of_variation"] = cv
        stats["stability"] = "稳定" if cv < 0.2 else "不稳定"

    return stats


def generate_benchmark_report(results_dir: Path) -> Dict[str, Any]:
    """生成基准测试报告"""
    print(f"\n🔍 正在聚合评估结果: {results_dir}")

    all_results = load_all_results(results_dir)

    if not all_results:
        print("❌ 未找到评估结果文件")
        return {}

    print(f"✅ 加载了 {len(all_results)} 条评估记录")

    # 按测试 ID 分组
    test_groups = aggregate_by_test_id(all_results)

    # 计算每组的统计数据
    benchmark_data = {}

    for group_key, group_results in test_groups.items():
        stats = calculate_statistics(group_results)
        benchmark_data[group_key] = stats

    # 全局摘要
    with_skill_results = [r for r in all_results if r["with_skill"]]
    baseline_results = [r for r in all_results if not r["with_skill"]]

    summary = {
        "total_evaluations": len(all_results),
        "with_skill": calculate_statistics(with_skill_results) if with_skill_results else {},
        "baseline": calculate_statistics(baseline_results) if baseline_results else {},
        "timestamp": datetime.now().isoformat()
    }

    report = {
        "summary": summary,
        "by_test_case": benchmark_data,
        "metadata": {
            "results_dir": str(results_dir),
            "total_result_files": len(list(results_dir.glob("eval_results_*.json")))
        }
    }

    return report


def print_benchmark_summary(report: Dict[str, Any]):
    """打印基准测试摘要"""
    summary = report.get("summary", {})

    print(f"\n{'='*80}")
    print("基准测试摘要")
    print(f"{'='*80}")

    print(f"\n总评估次数: {summary.get('total_evaluations', 0)}")

    # With-Skill 摘要
    if "with_skill" in summary and summary["with_skill"]:
        ws = summary["with_skill"]
        print(f"\n[With-Skill 模式]")
        print(f"  成功率: {ws['success_rate']*100:.1f}% ({ws['passed_runs']}/{ws['total_runs']})")
        print(f"  响应时间 (平均): {ws['response_time']['mean']:.2f}s")
        print(f"  响应时间 (中位数): {ws['response_time']['median']:.2f}s")

        if "stdev" in ws["response_time"]:
            print(f"  响应时间 (标准差): {ws['response_time']['stdev']:.2f}s")
            print(f"  稳定性: {ws.get('stability', 'N/A')}")

    # Baseline 摘要
    if "baseline" in summary and summary["baseline"]:
        bl = summary["baseline"]
        print(f"\n[Baseline 模式]")
        print(f"  成功率: {bl['success_rate']*100:.1f}% ({bl['passed_runs']}/{bl['total_runs']})")
        print(f"  响应时间 (平均): {bl['response_time']['mean']:.2f}s")
        print(f"  响应时间 (中位数): {bl['response_time']['median']:.2f}s")

        if "stdev" in bl["response_time"]:
            print(f"  响应时间 (标准差): {bl['response_time']['stdev']:.2f}s")
            print(f"  稳定性: {bl.get('stability', 'N/A')}")

    # 对比分析
    if "with_skill" in summary and "baseline" in summary and summary["with_skill"] and summary["baseline"]:
        ws_time = summary["with_skill"]["response_time"]["mean"]
        bl_time = summary["baseline"]["response_time"]["mean"]
        improvement = ((bl_time - ws_time) / bl_time * 100) if bl_time > 0 else 0

        print(f"\n[性能对比]")
        print(f"  响应时间改进: {improvement:+.1f}%")


def main():
    parser = argparse.ArgumentParser(description="聚合 Skill 评估基准数据")
    parser.add_argument(
        "--results-dir",
        required=True,
        help="评估结果目录路径"
    )
    parser.add_argument(
        "--output",
        help="输出报告文件路径（默认: benchmark_report.json）"
    )

    args = parser.parse_args()

    results_dir = Path(args.results_dir)
    if not results_dir.exists():
        print(f"❌ 错误: 结果目录不存在: {results_dir}")
        return

    # 生成报告
    report = generate_benchmark_report(results_dir)

    if not report:
        return

    # 保存报告
    output_path = Path(args.output) if args.output else results_dir / "benchmark_report.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"\n✅ 基准测试报告已保存: {output_path}")

    # 打印摘要
    print_benchmark_summary(report)


if __name__ == "__main__":
    main()
