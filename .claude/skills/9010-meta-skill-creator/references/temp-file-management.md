# 临时文件管理规范

所有 Skill 必须遵循统一的临时文件管理标准，以确保工作空间整洁且易于维护。

## 标准存放位置

所有生成的临时文件**必须**存储在以下目录：

`[项目根目录]/.skills_temp/[Skill 名称]/`

- **项目根目录**：用户工作区的根目录。
- **Skill 名称**：Skill 的编号及连字符命名（例如：`1020-git-sync-manager`）。

## 实现模式

在你的脚本中使用以下 Python 模式来可靠地定位并创建临时目录：

```python
from pathlib import Path

def get_temp_dir():
    """
    获取此 Skill 的标准临时目录。
    路径: [项目根目录]/.skills_temp/[Skill 名称]/
    """
    # 根据脚本位置推导项目根目录
    # (假设结构为: .agent/skills/[skill-name]/scripts/[script.py])
    script_path = Path(__file__).resolve()
    
    # 根据实际深度调整 .parents 索引。
    # 如果脚本位于 .agent/skills/foo/scripts/bar.py，则根目录在向上 4 级。
    # 安全回退方案：查找 .git 根目录或在简单脚本中使用当前工作目录 (cwd)。
    try:
        # 策略：向上遍历寻找 .agent 目录
        project_root = script_path
        while project_root.name != ".agent" and project_root.parent != project_root:
            project_root = project_root.parent
        project_root = project_root.parent # .agent 的父目录即为项目根目录
    except:
        project_root = Path.cwd()

    skill_name = script_path.parent.parent.name
    temp_dir = project_root / ".skills_temp" / skill_name
    temp_dir.mkdir(parents=True, exist_ok=True)
    return temp_dir
```

## 最佳实践

1.  **隔离性**：始终确保你是在写入自己 Skill 特定的子目录，而不是直接写入 `.skills_temp` 根目录。
2.  **命名规范**：为临时文件使用描述性的名称（例如：`analysis_result_20231024.json`）。
3.  **Git 忽略**：应将 `.skills_temp/` 目录添加到 `.gitignore` 中，以防止将临时产物提交到仓库。
