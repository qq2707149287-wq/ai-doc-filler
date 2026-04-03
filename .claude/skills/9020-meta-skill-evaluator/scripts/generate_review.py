#!/usr/bin/env python3
"""
生成 HTML 评估报告

Usage:
    python generate_review.py --results-dir .skills_temp/9020-meta-skill-evaluator/results/
    python generate_review.py --results-dir results/ --output review.html
"""

import argparse
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any


def load_all_results(results_dir: Path) -> List[Dict[str, Any]]:
    """加载所有评估结果"""
    all_results = []

    for result_file in sorted(results_dir.glob("eval_results_*.json")):
        with open(result_file, 'r', encoding='utf-8') as f:
            results = json.load(f)
            all_results.extend(results)

    return all_results


def generate_html_report(results: List[Dict[str, Any]], output_path: Path):
    """生成 HTML 报告"""
    # 基本统计
    with_skill = [r for r in results if r["with_skill"]]
    baseline = [r for r in results if not r["with_skill"]]

    with_skill_passed = sum(1 for r in with_skill if r.get("all_assertions_passed"))
    baseline_passed = sum(1 for r in baseline if r.get("all_assertions_passed"))

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Skill 评估报告</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
            padding: 20px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        h1 {{ color: #2c3e50; margin-bottom: 10px; }}
        h2 {{ color: #34495e; margin: 30px 0 15px; border-bottom: 2px solid #3498db; padding-bottom: 8px; }}
        h3 {{ color: #555; margin: 20px 0 10px; }}

        .meta {{ color: #7f8c8d; font-size: 14px; margin-bottom: 30px; }}

        .summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}

        .summary-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}

        .summary-card.baseline {{
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }}

        .summary-card h3 {{ color: white; margin: 0 0 10px; font-size: 14px; text-transform: uppercase; }}
        .summary-card .value {{ font-size: 32px; font-weight: bold; }}
        .summary-card .label {{ font-size: 14px; opacity: 0.9; }}

        .test-case {{
            background: #f8f9fa;
            border-left: 4px solid #3498db;
            padding: 20px;
            margin-bottom: 20px;
            border-radius: 4px;
        }}

        .test-case.failed {{ border-left-color: #e74c3c; }}
        .test-case.passed {{ border-left-color: #2ecc71; }}

        .test-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }}

        .badge {{
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: bold;
            text-transform: uppercase;
        }}

        .badge.passed {{ background: #2ecc71; color: white; }}
        .badge.failed {{ background: #e74c3c; color: white; }}
        .badge.with-skill {{ background: #3498db; color: white; }}
        .badge.baseline {{ background: #95a5a6; color: white; }}

        .prompt {{
            background: white;
            padding: 15px;
            border-radius: 4px;
            margin-bottom: 10px;
            font-family: 'Monaco', 'Courier New', monospace;
            font-size: 14px;
        }}

        .assertions {{
            margin-top: 15px;
        }}

        .assertion {{
            padding: 8px 12px;
            margin-bottom: 8px;
            border-radius: 4px;
            font-size: 13px;
        }}

        .assertion.passed {{ background: #d4edda; color: #155724; border-left: 3px solid #28a745; }}
        .assertion.failed {{ background: #f8d7da; color: #721c24; border-left: 3px solid #dc3545; }}

        .output {{
            background: #2d2d2d;
            color: #f8f8f2;
            padding: 15px;
            border-radius: 4px;
            margin-top: 10px;
            font-family: 'Monaco', 'Courier New', monospace;
            font-size: 12px;
            max-height: 300px;
            overflow-y: auto;
            white-space: pre-wrap;
            word-wrap: break-word;
        }}

        .meta-info {{
            display: flex;
            gap: 20px;
            margin-top: 10px;
            font-size: 13px;
            color: #7f8c8d;
        }}

        details {{ margin-top: 10px; }}
        summary {{
            cursor: pointer;
            padding: 8px;
            background: #ecf0f1;
            border-radius: 4px;
            user-select: none;
        }}
        summary:hover {{ background: #d5dbdb; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🎯 Skill 评估报告</h1>
        <div class="meta">
            生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} |
            总评估次数: {len(results)}
        </div>

        <h2>📊 性能摘要</h2>
        <div class="summary">
            <div class="summary-card">
                <h3>With-Skill 模式</h3>
                <div class="value">{with_skill_passed}/{len(with_skill)}</div>
                <div class="label">通过率: {with_skill_passed/len(with_skill)*100:.1f}%</div>
            </div>

            <div class="summary-card baseline">
                <h3>Baseline 模式</h3>
                <div class="value">{baseline_passed if baseline else 'N/A'}/{len(baseline) if baseline else '0'}</div>
                <div class="label">通过率: {baseline_passed/len(baseline)*100:.1f if baseline else 0}%</div>
            </div>
        </div>

        <h2>📝 测试用例详情</h2>
"""

    # 按测试 ID 分组
    test_groups = {}
    for result in results:
        test_id = result["test_id"]
        if test_id not in test_groups:
            test_groups[test_id] = []
        test_groups[test_id].append(result)

    # 生成每个测试用例的详情
    for test_id, group_results in test_groups.items():
        for result in group_results:
            status_class = "passed" if result.get("all_assertions_passed") else "failed"
            status_badge = "passed" if result.get("all_assertions_passed") else "failed"
            mode_badge = "with-skill" if result["with_skill"] else "baseline"

            html += f"""
        <div class="test-case {status_class}">
            <div class="test-header">
                <h3>测试 {result['test_id']}</h3>
                <div>
                    <span class="badge {mode_badge}">{mode_badge.replace('-', ' ')}</span>
                    <span class="badge {status_badge}">{status_badge}</span>
                </div>
            </div>

            <div class="prompt">
                <strong>Prompt:</strong> {result['prompt']}
            </div>

            <div class="meta-info">
                <span>⏱️ 响应时间: {result['response_time']:.2f}s</span>
                <span>🕐 {result['timestamp']}</span>
            </div>
"""

            # 断言结果
            if result.get("assertions"):
                html += """
            <div class="assertions">
                <strong>断言验证:</strong>
"""
                for assertion in result["assertions"]:
                    assertion_class = "passed" if assertion["passed"] else "failed"
                    icon = "✅" if assertion["passed"] else "❌"
                    html += f"""
                <div class="assertion {assertion_class}">
                    {icon} {assertion['description']}: {assertion['message']}
                </div>
"""
                html += """
            </div>
"""

            # 输出（可折叠）
            html += f"""
            <details>
                <summary>查看完整输出</summary>
                <div class="output">{result['output']}</div>
            </details>
        </div>
"""

    html += """
    </div>
</body>
</html>
"""

    # 写入文件
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)


def main():
    parser = argparse.ArgumentParser(description="生成 HTML 评估报告")
    parser.add_argument(
        "--results-dir",
        required=True,
        help="评估结果目录路径"
    )
    parser.add_argument(
        "--output",
        default="review.html",
        help="输出 HTML 文件路径（默认: review.html）"
    )

    args = parser.parse_args()

    results_dir = Path(args.results_dir)
    if not results_dir.exists():
        print(f"❌ 错误: 结果目录不存在: {results_dir}")
        return

    print(f"\n🔍 正在加载评估结果: {results_dir}")

    results = load_all_results(results_dir)

    if not results:
        print("❌ 未找到评估结果文件")
        return

    print(f"✅ 加载了 {len(results)} 条评估记录")

    # 生成 HTML
    output_path = Path(args.output)
    generate_html_report(results, output_path)

    print(f"\n✅ HTML 报告已生成: {output_path}")
    print(f"\n在浏览器中打开查看:")
    print(f"  file://{output_path.absolute()}")


if __name__ == "__main__":
    main()
