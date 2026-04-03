#!/usr/bin/env python3
"""
生成文档索引文件 (Smart Version)。

用法:
    python generate_index.py <目录路径>
"""

import re
import argparse
from pathlib import Path
from typing import NamedTuple

# 命名规范正则：NNNN_名称.md
NAMING_PATTERN = re.compile(r'^(\d{4})_(.+)\.md$')

# 序号范围定义 (用于标准命名的文件)
NUMBER_RANGES = {
    (10, 90): "核心文档",
    (100, 190): "配置与部署",
    (200, 290): "报告与检查",
    (300, 999): "其他文档"
}

# 关键字启发式规则 (用于未编号的文件)
KEYWORD_MAPPINGS = {
    "核心文档": ["需求", "PRD", "架构", "设计", "API", "接口", "UI", "UX", "技术栈", "Tech Stack"],
    "配置与部署": ["配置", "部署", "环境", "Env", "Deploy", "Install", "Guide", "TWEAKCN"], # TweakCN 放在配置里似乎合理（作为设计资源）
    "报告与检查": ["报告", "检查", "测试", "Test", "Check", "Report", "Plan", "Review"],
    "未分类资源": ["README", "说明", "Resource", "Example"]
}

class DocFile(NamedTuple):
    """文档文件信息"""
    path: Path
    name: str
    number: int | None
    title: str | None
    is_valid: bool
    content_snippet: str  # 用于智能推断


def parse_filename(filename: str) -> tuple[int | None, str | None, bool]:
    match = NAMING_PATTERN.match(filename)
    if match:
        return int(match.group(1)), match.group(2), True
    return None, filename.replace(".md", ""), False


def infer_category(d: DocFile) -> str:
    """根据编号或内容推断分类"""
    
    # 1. 优先使用编号判断 (如果是标准命名)
    if d.is_valid and d.number is not None:
        for (low, high), cat_name in NUMBER_RANGES.items():
            if low <= d.number <= high:
                return cat_name
    
    # 2. 如果没有编号，使用关键词进行内容判定 (Naive Bayesian Lite)
    # 组合文件名和前50行内容进行匹配
    search_text = f"{d.name} {d.title} {d.content_snippet}".lower()
    
    for category, keywords in KEYWORD_MAPPINGS.items():
        for kw in keywords:
            if kw.lower() in search_text:
                return category
                
    # 3. 实在判定不出来
    return "未分类资源 / 其他"


def scan_directory(dir_path: Path) -> list[DocFile]:
    docs = []
    index_filename = "0100_文档索引.md"
    
    for item in dir_path.iterdir():
        if item.is_file() and item.suffix == '.md':
            if item.name == index_filename:
                continue
                
            number, title, is_valid = parse_filename(item.name)
            
            # 读取前 50 行作为特征
            try:
                content_snippet = item.read_text(encoding='utf-8')[:1000] # 前1000字符
            except:
                content_snippet = ""
                
            docs.append(DocFile(
                path=item,
                name=item.name,
                number=number,
                title=title,
                is_valid=is_valid,
                content_snippet=content_snippet
            ))
            
    # 排序：有编号的在前，无编号的按字母序
    return sorted(docs, key=lambda d: (0 if d.number else 1, d.number or 0, d.name))


def generate_index(docs: list[DocFile], dir_path: Path) -> str:
    lines = ["# 文档索引\n", f"> 自动生成于 {dir_path.name}\n"]
    
    # 按推断的类别分组
    categorized_docs = {}
    # 定义显示顺序
    category_order = ["核心文档", "配置与部署", "报告与检查", "其他文档", "未分类资源 / 其他"]
    
    for d in docs:
        cat = infer_category(d)
        if cat not in categorized_docs:
            categorized_docs[cat] = []
        categorized_docs[cat].append(d)
        
    for cat in category_order:
        if cat in categorized_docs and categorized_docs[cat]:
            lines.append(f"\n## {cat}\n")
            # 组内排序
            sorted_group = sorted(categorized_docs[cat], key=lambda d: (0 if d.number else 1, d.number or 0, d.name))
            
            for d in sorted_group:
                # 显示名称优化：如果是标准命名，去掉编号前缀显示；否则显示全名
                display = f"{d.number:04d}_{d.title}" if d.is_valid else d.title
                lines.append(f"- [{display}](./{d.name})")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="扫描目录并生成 0100_文档索引.md (Smart Mode)")
    parser.add_argument("directory", help="要扫描的目录路径")
    
    args = parser.parse_args()
    dir_path = Path(args.directory)
    
    if not dir_path.is_dir():
        print(f"错误: {dir_path} 不是有效目录")
        return
    
    docs = scan_directory(dir_path)
    if not docs:
        print("未找到任何 markdown 文档。")
        return
        
    index_content = generate_index(docs, dir_path)
    index_path = dir_path / "0100_文档索引.md"
    index_path.write_text(index_content, encoding='utf-8')
    print(f"✅ 智能索引已生成: {index_path} (共 {len(docs)} 个文件)")


if __name__ == "__main__":
    main()
