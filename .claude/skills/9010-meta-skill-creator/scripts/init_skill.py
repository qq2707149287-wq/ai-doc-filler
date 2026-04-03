#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Skill 初始化器 - 从模板创建一个新的 Skill

用法:
    init_skill.py <skill-name> --path <path> [--category <category>]

示例:
    # 使用预定义类别
    init_skill.py content-analyzer --path skills --category doc
    
    # 自动推断（从 skill-name 中提取前缀）
    init_skill.py doc-content-analyzer --path skills
    
    # 创建新类别
    init_skill.py api-client-generator --path skills --category api
"""

import sys
import re
from pathlib import Path


# 预定义类别配置（可扩展）
PREDEFINED_CATEGORIES = {
    'doc': {
        'prefix': 'doc-',
        'range_start': 1000,
        'range_end': 1999,
        'first_id': 1010,
        'description': '📄 文档处理'
    },
    'tool': {
        'prefix': 'tool-',
        'range_start': 2000,
        'range_end': 2999,
        'first_id': 2010,
        'description': '🔧 开发工具'
    },
    'git': {
        'prefix': 'git-',
        'range_start': 3000,
        'range_end': 3999,
        'first_id': 3010,
        'description': '🔀 版本控制'
    },
    'meta': {
        'prefix': 'meta-',
        'range_start': 9000,
        'range_end': 9999,
        'first_id': 9010,
        'description': '⚙️ 元技能'
    }
}

# 可用的编号范围（避免冲突）
AVAILABLE_RANGES = [
    (1000, 1999),  # doc
    (2000, 2999),  # tool
    (3000, 3999),  # git
    (4000, 4999),  # 预留
    (5000, 5999),  # 预留
    (6000, 6999),  # 预留
    (7000, 7999),  # 预留
    (8000, 8999),  # 预留
    (9000, 9999),  # meta
]


SKILL_TEMPLATE = """---
name: {skill_name}
description: "#{skill_id} [待办: 完整且信息丰富的解释，说明此 Skill 做什么以及何时使用它。包括何时使用此 Skill - 触发它的特定场景、文件类型或任务。]"
---

# {skill_title}

## 概览 (Overview)

[待办: 1-2 句话解释此 Skill 启用了什么功能]

## 构建此 Skill (Structuring This Skill)

[待办: 选择最适合此 Skill 用途的结构。常见模式：

**1. 基于工作流 (Workflow-Based)** (最适合顺序流程)
- 适用于有清晰步骤的过程
- 示例：DOCX Skill 使用 "工作流决策树" → "读取" → "创建" → "编辑"
- 结构：## 概览 → ## 工作流决策树 → ## 步骤 1 → ## 步骤 2...

**2. 基于任务 (Task-Based)** (最适合工具集合)
- 适用于提供不同操作/能力的 Skill
- 示例：PDF Skill 使用 "快速开始" → "合并 PDF" → "拆分 PDF" → "提取文本"
- 结构：## 概览 → ## 快速开始 → ## 任务类别 1 → ## 任务类别 2...

**3. 参考/指南 (Reference/Guidelines)** (最适合标准或规范)
- 适用于品牌指南、编码标准或需求
- 示例：品牌风格使用 "品牌指南" → "颜色" → "排版" → "特性"
- 结构：## 概览 → ## 指南 → ## 规范 → ## 用法...

**4. 基于能力 (Capabilities-Based)** (最适合集成系统)
- 适用于提供多个相互关联特性的 Skill
- 示例：产品管理使用 "核心能力" → 编号的能力列表
- 结构：## 概览 → ## 核心能力 → ### 1. 特性 → ### 2. 特性...

模式可以根据需要进行混合和匹配。大多数 Skill 结合了多种模式（例如，从基于任务开始，为复杂操作添加工作流）。

完成后删除整个 "构建此 Skill" 部分 - 这只是指导。]

## [待办: 根据选择的结构替换为第一个主要部分]

[待办: 在此处添加内容。参阅现有 Skill 中的示例：
- 技术 Skill 的代码示例
- 复杂工作流的决策树
- 带有现实用户请求的具体示例
- 按需引用脚本/模板/参考资料]

## 资源 (Resources)

此 Skill 包含示例资源目录，演示如何组织不同类型的打包资源：

### scripts/
可直接运行以执行特定操作的可执行代码（Python/Bash 等）。

**来自其他 Skill 的示例：**
- PDF Skill: `fill_fillable_fields.py`, `extract_form_field_info.py` - PDF 操作工具
- DOCX Skill: `document.py`, `utilities.py` - 文档处理 Python 模块

**适用于：** Python 脚本、Shell 脚本或任何执行自动化、数据处理或特定操作的可执行代码。

**注意：** 脚本无需加载到上下文中即可执行，但仍可被 Claude 读取以进行修补或环境调整。

### references/
用于按需加载到上下文中以通知 Claude 流程和思考的文档和参考资料。

**来自其他 Skill 的示例：**
- 产品管理: `communication.md`, `context_building.md` - 详细的工作流指南
- BigQuery: API 参考文档和查询示例
- 金融: 架构文档，公司政策

**适用于：** 深度文档、API 参考、数据库架构、综合指南或任何 Claude 在工作时应参考的详细信息。

### assets/
不打算加载到上下文中，而是用于 Claude 生成的输出中的文件。

**来自其他 Skill 的示例：**
- 品牌风格: PowerPoint 模板文件 (.pptx)，徽标文件
- 前端构建器: HTML/React 样板项目目录
- 排版: 字体文件 (.ttf, .woff2)

**适用于：** 模板、样板代码、文档模板、图像、图标、字体或任何用于最终输出的文件。

---

**任何不需要的目录都可以删除。** 不是每个 Skill 都需要所有三种类型的资源。

### 临时文件管理 (Temporary File Management)

如果你的 Skill 生成临时文件，它们**必须**存储在：
`[项目根目录]/.skills_temp/[Skill 名称]/`

使用示例脚本中的标准 `get_temp_dir()` 模式。
查看 `9010-meta-skill-creator/references/temp-file-management.md` 获取完整指南。

示例：
如果此 Skill 需要生成报告，请遵循以下规范：
`[项目根目录]/.skills_temp/{skill_name}/`
"""

EXAMPLE_SCRIPT = '''#!/usr/bin/env python3
"""
{skill_name} 的示例辅助脚本

此脚本演示了处理临时文件的标准方式。
"""
import sys
from pathlib import Path

def get_temp_dir():
    """
    获取此 Skill 的标准临时目录。
    路径: [项目根目录]/.skills_temp/{skill_name}/
    """
    # 根据脚本位置推导项目根目录
    # 结构: skills/{skill_name}/scripts/script.py
    # 所以我们向上 3 级以到达项目根目录
    try:
        script_path = Path(__file__).resolve()
        # skills/{skill_name}/scripts/script.py -> 项目根目录
        project_root = script_path.parents[3]
    except IndexError:
        # 用于测试或非标准结构的回退
        project_root = Path.cwd()

    temp_dir = project_root / ".skills_temp" / "{skill_name}"
    temp_dir.mkdir(parents=True, exist_ok=True)
    return temp_dir

def main():
    try:
        temp_dir = get_temp_dir()
        print(f"✅ 临时目录已准备就绪: {{temp_dir}}")
        
        # 待办: 在此处添加你的实际脚本逻辑
        # 写入临时文件的示例:
        # temp_file = temp_dir / "output.json"
        # temp_file.write_text("{{}}")
        
    except Exception as e:
        print(f"❌ 错误: {{e}}")
        sys.exit(1)

if __name__ == "__main__":
    main()
'''

EXAMPLE_REFERENCE = """# {skill_title} 的参考文档

这是详细参考文档的占位符。
替换为实际参考内容，如果不需要则删除。

来自其他 Skill 的真实参考文档示例：
- product-management/references/communication.md - 状态更新综合指南
- product-management/references/context_building.md - 关于收集上下文的深度剖析
- bigquery/references/ - API 参考和查询示例

## 何时参考文档有用

参考文档非常适合：
- 综合 API 文档
- 详细的工作流指南
- 复杂的多步骤流程
- 对于主 SKILL.md 来说太长的信息
- 仅在特定用例中需要的内容

## 结构建议

### API 参考示例
- 概览
- 认证
- 带示例的端点
- 错误代码
- 速率限制

### 工作流指南示例
- 先决条件
- 分步说明
- 常见模式
- 故障排除
- 最佳实践
"""

EXAMPLE_ASSET = """# 示例资产文件

此占位符代表资产文件存储的位置。
替换为实际资产文件（模板、图像、字体等），如果不需要则删除。

资产文件**不**打算加载到上下文中，而是用于 Claude 生成的输出中。

来自其他 Skill 的示例资产文件：
- 品牌指南: logo.png, slides_template.pptx
- 前端构建器: hello-world/ 包含 HTML/React 样板的目录
- 排版: custom-font.ttf, font-family.woff2
- 数据: sample_data.csv, test_dataset.json

## 常见资产类型

- 模板: .pptx, .docx, 样板目录
- 图像: .png, .jpg, .svg, .gif
- 字体: .ttf, .otf, .woff, .woff2
- 样板代码: 项目目录, 启动文件
- 图标: .ico, .svg
- 数据文件: .csv, .json, .xml, .yaml

注意：这是一个文本占位符。实际资产可以是任何文件类型。
"""


def validate_skill_name(skill_name):
    """
    验证 Skill 名称是否符合规范。
    
    规则:
    - 只能包含小写字母、数字和连字符
    - 不能以数字或连字符开头
    - 不能以连字符结尾
    - 不能包含连续连字符
    - 长度在 2-40 个字符之间
    
    返回: (is_valid, error_message)
    """
    if not skill_name:
        return False, "Skill 名称不能为空"
    
    # 检查长度
    if len(skill_name) < 2:
        return False, "Skill 名称太短（至少 2 个字符）"
    if len(skill_name) > 40:
        return False, "Skill 名称太长（最多 40 个字符）"
    
    # 检查是否包含大写字母
    if skill_name != skill_name.lower():
        return False, f"Skill 名称必须全小写，建议改为: {skill_name.lower()}"
    
    # 检查是否只包含有效字符 [a-z0-9-]
    if not re.match(r'^[a-z0-9-]+$', skill_name):
        invalid_chars = set(re.findall(r'[^a-z0-9-]', skill_name))
        return False, f"Skill 名称包含无效字符: {invalid_chars}（只允许 a-z, 0-9, -）"
    
    # 检查是否以数字开头
    if skill_name[0].isdigit():
        return False, "Skill 名称不能以数字开头"
    
    # 检查是否以连字符开头或结尾
    if skill_name.startswith('-'):
        return False, "Skill 名称不能以连字符开头"
    if skill_name.endswith('-'):
        return False, "Skill 名称不能以连字符结尾"
    
    # 检查是否包含连续连字符
    if '--' in skill_name:
        return False, "Skill 名称不能包含连续连字符"
    
    return True, None


def normalize_skill_name(skill_name):
    """
    规范化 Skill 名称，自动修复常见问题。
    
    操作:
    - 转换为小写
    - 去除首尾空格
    - 将空格和下划线替换为连字符
    - 移除连续的连字符
    - 移除首尾的连字符
    
    返回: (normalized_name, was_modified)
    """
    original = skill_name
    
    # 去除首尾空格
    skill_name = skill_name.strip()
    
    # 转换为小写
    skill_name = skill_name.lower()
    
    # 将空格和下划线替换为连字符
    skill_name = skill_name.replace(' ', '-').replace('_', '-')
    
    # 移除连续的连字符
    while '--' in skill_name:
        skill_name = skill_name.replace('--', '-')
    
    # 移除首尾的连字符
    skill_name = skill_name.strip('-')
    
    was_modified = skill_name != original
    
    return skill_name, was_modified


def title_case_skill_name(skill_name):
    """将连字符连接的 Skill 名称转换为标题大小写以供显示。"""
    return ' '.join(word.capitalize() for word in skill_name.split('-'))


def extract_prefix_from_name(skill_name):
    """
    从 skill-name 中提取前缀。
    例如: 'doc-content-analyzer' -> 'doc-'
         'api-client' -> 'api-'
    """
    parts = skill_name.split('-')
    if len(parts) >= 2:
        return f"{parts[0]}-"
    return None


def scan_existing_categories(parent_path):
    """
    扫描现有 Skill 目录，识别所有已使用的类别。
    
    返回: dict {prefix: {range_start, range_end, max_code}}
    """
    parent_path = Path(parent_path).resolve()
    categories = {}
    
    if not parent_path.exists():
        return categories
    
    for item in parent_path.iterdir():
        if item.is_dir():
            match = re.match(r'^(\d{4})-([a-z]+)-', item.name)
            if match:
                code = int(match.group(1))
                prefix = f"{match.group(2)}-"
                
                if prefix not in categories:
                    # 推断范围（千位数）
                    range_start = (code // 1000) * 1000
                    range_end = range_start + 999
                    categories[prefix] = {
                        'range_start': range_start,
                        'range_end': range_end,
                        'max_code': code
                    }
                else:
                    # 更新最大编号
                    if code > categories[prefix]['max_code']:
                        categories[prefix]['max_code'] = code
    
    return categories


def find_available_range(existing_categories):
    """
    找到一个未使用的编号范围。
    """
    used_ranges = set()
    for cat in existing_categories.values():
        used_ranges.add((cat['range_start'], cat['range_end']))
    
    for available_range in AVAILABLE_RANGES:
        if available_range not in used_ranges:
            return available_range
    
    # 如果所有预定义范围都用完了，使用更高的范围
    max_used = max([r[1] for r in used_ranges]) if used_ranges else 0
    new_start = ((max_used // 1000) + 1) * 1000
    return (new_start, new_start + 999)


def get_category_config(prefix, parent_path):
    """
    获取或创建类别配置。
    
    优先级:
    1. 预定义类别
    2. 现有类别（从目录扫描）
    3. 新建类别
    """
    # 检查预定义类别
    for key, config in PREDEFINED_CATEGORIES.items():
        if config['prefix'] == prefix:
            return config, True  # 返回配置和是否为预定义
    
    # 扫描现有类别
    existing_categories = scan_existing_categories(parent_path)
    
    if prefix in existing_categories:
        # 使用现有类别
        cat = existing_categories[prefix]
        return {
            'prefix': prefix,
            'range_start': cat['range_start'],
            'range_end': cat['range_end'],
            'first_id': cat['range_start'] + 10,
            'description': f'自定义类别 ({prefix[:-1]})'
        }, False
    
    # 创建新类别
    new_range = find_available_range(existing_categories)
    print(f"📝 创建新类别: {prefix[:-1]}")
    print(f"   分配编号范围: {new_range[0]}-{new_range[1]}")
    
    return {
        'prefix': prefix,
        'range_start': new_range[0],
        'range_end': new_range[1],
        'first_id': new_range[0] + 10,
        'description': f'自定义类别 ({prefix[:-1]})'
    }, False


def get_next_code(parent_path, category_config):
    """
    根据类别配置扫描父目录中已有的 Skill ID，返回下一个可用 ID。
    """
    range_start = category_config['range_start']
    range_end = category_config['range_end']
    first_id = category_config['first_id']
    prefix = category_config['prefix']
    
    parent_path = Path(parent_path).resolve()
    
    if not parent_path.exists():
        return first_id
    
    max_code = range_start - 10  # 初始值设为范围开始前
    
    for item in parent_path.iterdir():
        if item.is_dir():
            # 只匹配当前前缀的 Skill
            pattern = rf'^(\d{{4}})-{re.escape(prefix)}'
            match = re.match(pattern, item.name)
            if match:
                code = int(match.group(1))
                # 只考虑当前类别范围内的编号
                if range_start <= code <= range_end and code > max_code:
                    max_code = code
    
    # 如果没有找到该类别的 Skill，返回首个 ID
    if max_code < range_start:
        return first_id
    
    # 下一个 10 的倍数
    next_code = ((max_code // 10) + 1) * 10
    
    # 确保不超出范围
    if next_code > range_end:
        print(f"⚠️ 警告: 类别 '{prefix[:-1]}' 的编号已接近上限")
    
    return next_code


def init_skill(skill_name, path, category=None):
    """
    使用 SKILL.md 模板初始化一个新的 Skill 目录。

    参数:
        skill_name: 用户提供的 Skill 名称
        path: 应创建 Skill 目录的路径
        category: 可选的类别键或前缀

    返回:
        创建的 Skill 目录的路径，如果出错则返回 None
    """
    # 第一步：规范化名称
    normalized_name, was_modified = normalize_skill_name(skill_name)
    if was_modified:
        print(f"📝 已自动规范化名称: '{skill_name}' → '{normalized_name}'")
        skill_name = normalized_name
    
    # 第二步：验证名称
    is_valid, error_msg = validate_skill_name(skill_name)
    if not is_valid:
        print(f"❌ 错误: {error_msg}")
        print("\n命名规范:")
        print("  ✓ 只能包含小写字母、数字和连字符")
        print("  ✓ 不能以数字或连字符开头/结尾")
        print("  ✓ 长度 2-40 个字符")
        print("  示例: doc-content-analyzer, tool-validator")
        return None
    
    # 确定前缀
    prefix = None
    
    if category:
        # 用户指定了类别
        if category in PREDEFINED_CATEGORIES:
            prefix = PREDEFINED_CATEGORIES[category]['prefix']
        else:
            # 假设 category 就是前缀（去掉可能的 '-'）
            prefix = category if category.endswith('-') else f"{category}-"
    else:
        # 尝试从 skill_name 中提取前缀
        prefix = extract_prefix_from_name(skill_name)
        
        if prefix:
            # 从 skill_name 中移除前缀
            skill_name = skill_name[len(prefix):]
        else:
            print("❌ 错误: 无法确定类别")
            print("   请使用 --category 参数指定类别，或在 skill-name 中包含前缀")
            print("   例如: doc-content-analyzer 或 --category doc")
            return None
    
    # 获取类别配置
    cat_config, is_predefined = get_category_config(prefix, path)
    
    # 自动计算编号并添加前缀
    code = get_next_code(path, cat_config)
    
    # 如果 skill_name 已经包含前缀，不要重复添加
    if not skill_name.startswith(prefix):
        full_name = f"{code:04d}-{prefix}{skill_name}"
    else:
        full_name = f"{code:04d}-{skill_name}"
    
    # 确定 Skill 目录路径
    skill_dir = Path(path).resolve() / full_name

    # 检查目录是否已存在
    if skill_dir.exists():
        print(f"❌ 错误: Skill 目录已存在: {skill_dir}")
        return None

    # 创建 Skill 目录
    try:
        skill_dir.mkdir(parents=True, exist_ok=False)
        print(f"✅ 已创建 Skill 目录: {skill_dir}")
        print(f"   类别: {cat_config['description']}")
        if not is_predefined:
            print(f"   编号范围: {cat_config['range_start']}-{cat_config['range_end']}")
    except Exception as e:
        print(f"❌ 创建目录出错: {e}")
        return None

    # 从模板创建 SKILL.md
    skill_title = title_case_skill_name(full_name.split('-', 1)[1])  # 去掉编号
    skill_content = SKILL_TEMPLATE.format(
        skill_name=full_name,
        skill_id=f"{code:04d}",
        skill_title=skill_title
    )

    skill_md_path = skill_dir / 'SKILL.md'
    try:
        skill_md_path.write_text(skill_content, encoding='utf-8')
        print("✅ 已创建 SKILL.md")
    except Exception as e:
        print(f"❌ 创建 SKILL.md 出错: {e}")
        return None

    # 创建带有示例文件的资源目录
    try:
        # 创建带有示例脚本的 scripts/ 目录
        scripts_dir = skill_dir / 'scripts'
        scripts_dir.mkdir(exist_ok=True)
        example_script = scripts_dir / 'example.py'
        example_script.write_text(EXAMPLE_SCRIPT.format(skill_name=full_name), encoding='utf-8')
        example_script.chmod(0o755)
        print("✅ 已创建 scripts/example.py")

        # 创建带有示例参考文档的 references/ 目录
        references_dir = skill_dir / 'references'
        references_dir.mkdir(exist_ok=True)
        example_reference = references_dir / 'api_reference.md'
        example_reference.write_text(EXAMPLE_REFERENCE.format(skill_title=skill_title), encoding='utf-8')
        print("✅ 已创建 references/api_reference.md")

        # 创建带有示例资产占位符的 assets/ 目录
        assets_dir = skill_dir / 'assets'
        assets_dir.mkdir(exist_ok=True)
        example_asset = assets_dir / 'example_asset.txt' 
        example_asset.write_text(EXAMPLE_ASSET, encoding='utf-8')
        print("✅ 已创建 assets/example_asset.txt")
    except Exception as e:
        print(f"❌ 创建资源目录出错: {e}")
        return None

    # 打印后续步骤
    print(f"\n✅ Skill '{full_name}' 已成功初始化于 {skill_dir}")
    print("\n后续步骤:")
    print("1. 编辑 SKILL.md 以完成待办事项并更新描述")
    print("2. 自定义或删除 scripts/, references/, 和 assets/ 中的示例文件")
    print("3. 准备好检查 Skill 结构时运行验证器")

    return skill_dir


def main():
    # 检查参数
    if len(sys.argv) < 4 or sys.argv[2] != '--path':
        print("用法: init_skill.py <skill-name> --path <path> [--category <category>]")
        print("\nSkill 名称格式:")
        print("  方式1: 包含前缀 (例如: doc-content-analyzer)")
        print("  方式2: 不含前缀 + --category 参数")
        print("\n预定义类别:")
        for key, config in PREDEFINED_CATEGORIES.items():
            print(f"  {key:6} - {config['description']} (编号范围: {config['range_start']}-{config['range_end']})")
        print("\n自定义类别:")
        print("  可以使用任意前缀创建新类别，系统会自动分配编号范围")
        print("\n示例:")
        print("  # 使用预定义类别")
        print("  init_skill.py content-analyzer --path skills --category doc")
        print("    → 创建: 1040-doc-content-analyzer")
        print("\n  # 从名称中自动推断")
        print("  init_skill.py tool-env-checker --path skills")
        print("    → 创建: 2020-tool-env-checker")
        print("\n  # 创建新类别")
        print("  init_skill.py api-client --path skills --category api")
        print("    → 创建: 4010-api-client (自动分配新范围)")
        sys.exit(1)

    skill_name = sys.argv[1]
    path = sys.argv[3]
    category = None
    
    # 检查是否有 --category 参数
    if len(sys.argv) >= 6 and sys.argv[4] == '--category':
        category = sys.argv[5]

    print(f"🚀 正在初始化 Skill: {skill_name}")
    print(f"   位置: {path}")
    if category:
        print(f"   指定类别: {category}")
    print()

    result = init_skill(skill_name, path, category)

    if result:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
