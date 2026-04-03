#!/usr/bin/env python3
"""
扫描文档目录，验证命名规范并生成报告。

用法:
    python scan_docs.py <目录路径> [--fix]

参数:
    目录路径    要扫描的文档目录
    --fix       自动重命名不规范的文件（需确认）
"""

import os
import re
import sys
import argparse
from pathlib import Path
from typing import NamedTuple

# 命名规范正则：NNNN_名称.md
NAMING_PATTERN = re.compile(r'^(\d{4})_(.+)\.md$')

# 序号范围定义
NUMBER_RANGES = {
    (10, 90): "核心文档",
    (100, 190): "配置与部署",
    (200, 290): "报告与检查",
    (300, 999): "其他文档"
}


class DocFile(NamedTuple):
    """文档文件信息"""
    path: Path
    name: str
    number: int | None
    title: str | None
    is_valid: bool


def parse_filename(filename: str) -> tuple[int | None, str | None, bool]:
    """解析文件名，返回 (序号, 标题, 是否有效)"""
    match = NAMING_PATTERN.match(filename)
    if match:
        return int(match.group(1)), match.group(2), True
    return None, None, False


def scan_directory(dir_path: Path) -> list[DocFile]:
    """扫描目录中的所有 .md 文件"""
    docs = []
    for item in dir_path.iterdir():
        if item.is_file() and item.suffix == '.md':
            number, title, is_valid = parse_filename(item.name)
            docs.append(DocFile(
                path=item,
                name=item.name,
                number=number,
                title=title,
                is_valid=is_valid
            ))
    # 无需排序，报告生成时会处理
    return docs


def suggest_name(filename: str, used_numbers: set[int]) -> str:
    """为不规范的文件建议新名称"""
    # 移除扩展名
    base = filename.rsplit('.', 1)[0]
    
    # 清理名称
    clean_name = re.sub(r'[^\w\u4e00-\u9fff]+', '_', base).strip('_')
    if len(clean_name) > 30:
        clean_name = clean_name[:30]
    
    # 分配序号（从0300开始）
    new_num = 300
    while new_num in used_numbers:
        new_num += 10
    used_numbers.add(new_num)
    
    return f"{new_num:04d}_{clean_name}.md"


def generate_report(docs: list[DocFile]) -> str:
    """生成整理报告"""
    valid = sorted([d for d in docs if d.is_valid], key=lambda x: x.number or 9999)
    invalid = [d for d in docs if not d.is_valid]
    used_numbers = {d.number for d in valid if d.number}
    
    lines = ["# 文档整理报告\n"]
    
    # 已规范文件
    lines.append(f"## ✅ 已规范文件 ({len(valid)}个)\n")
    if valid:
        lines.append("| 序号 | 文件名 |")
        lines.append("|------|--------|")
        for d in valid:
            lines.append(f"| {d.number:04d} | {d.title}.md |")
    lines.append("")
    
    # 待整理文件
    lines.append(f"## ⚠️ 待整理文件 ({len(invalid)}个)\n")
    if invalid:
        lines.append("| 当前名称 | 建议名称 |")
        lines.append("|---------|---------|")
        for d in invalid:
            suggested = suggest_name(d.name, used_numbers)
            lines.append(f"| {d.name} | {suggested} |")
    else:
        lines.append("无待整理文件。\n")
    
    return "\n".join(lines)


def fix_filenames(docs: list[DocFile], dir_path: Path) -> list[tuple[str, str]]:
    """重命名不规范的文件，返回重命名记录"""
    invalid = [d for d in docs if not d.is_valid]
    valid = [d for d in docs if d.is_valid]
    used_numbers = {d.number for d in valid if d.number}
    
    if not invalid:
        print("\n✅ 所有文件已符合规范，无需修改。")
        return []
    
    # 生成重命名计划
    rename_plan = []
    for d in invalid:
        new_name = suggest_name(d.name, used_numbers)
        rename_plan.append((d.path, d.name, new_name))
    
    # 显示重命名计划
    print("\n" + "=" * 50)
    print("📝 重命名计划")
    print("=" * 50)
    for _, old_name, new_name in rename_plan:
        print(f"  {old_name}")
        print(f"  → {new_name}")
        print()
    
    # 请求确认
    confirm = input(f"确认重命名以上 {len(rename_plan)} 个文件? [y/N]: ").strip().lower()
    
    if confirm != 'y':
        print("❌ 已取消重命名操作。")
        return []
    
    # 执行重命名
    renamed = []
    for file_path, old_name, new_name in rename_plan:
        new_path = file_path.parent / new_name
        try:
            file_path.rename(new_path)
            renamed.append((old_name, new_name))
            print(f"✓ {old_name} → {new_name}")
        except Exception as e:
            print(f"✗ 重命名失败 {old_name}: {e}")
    
    print(f"\n🎉 成功重命名 {len(renamed)} 个文件。")
    return renamed


def main():
    parser = argparse.ArgumentParser(description="扫描文档目录并验证命名规范")
    parser.add_argument("directory", help="要扫描的目录路径")
    parser.add_argument("--fix", action="store_true", help="自动重命名不规范的文件")
    parser.add_argument("--yes", "-y", action="store_true", help="跳过确认直接执行")
    
    args = parser.parse_args()
    dir_path = Path(args.directory)
    
    if not dir_path.is_dir():
        print(f"错误: {dir_path} 不是有效目录")
        sys.exit(1)
    
    docs = scan_directory(dir_path)
    report = generate_report(docs)
    print(report)
    
    # 执行重命名
    if args.fix:
        if args.yes:
            # 跳过确认直接执行
            invalid = [d for d in docs if not d.is_valid]
            valid = [d for d in docs if d.is_valid]
            used_numbers = {d.number for d in valid if d.number}
            
            for d in invalid:
                new_name = suggest_name(d.name, used_numbers)
                new_path = d.path.parent / new_name
                try:
                    d.path.rename(new_path)
                    print(f"✓ {d.name} → {new_name}")
                except Exception as e:
                    print(f"✗ 重命名失败 {d.name}: {e}")
        else:
            fix_filenames(docs, dir_path)


if __name__ == "__main__":
    main()
