# 完整评估工作流详解

本文档详细说明如何使用 9020-skill-evaluator 进行完整的 Skill 评估、测试和优化流程。

## 工作流概览

```
[1. 准备阶段]
    ↓
[2. 测试用例开发]
    ↓
[3. 首次评估运行（无断言）]
    ↓
[4. 断言补充]
    ↓
[5. 完整评估运行]
    ↓
[6. 结果分析]
    ↓
[7. Skill 改进]
    ↓
[8. 触发器优化（可选）]
    ↓
[9. 基准测试]
    ↓
[10. 报告生成]
```

## 详细步骤

### 步骤 1：准备阶段

**前置条件：**
- ✅ 已有需要测试的 Skill
- ✅ Skill 的 SKILL.md 已完成
- ✅ 对 Skill 的预期行为有清晰理解

**准备工作：**
1. 确认 Skill 所在路径（如 `skills/4040-ui-standalone-prototyper/`）
2. 阅读 SKILL.md，理解功能和触发条件
3. 思考 2-3 个典型使用场景

### 步骤 2：测试用例开发

#### 2.1 创建评估文件模板

```bash
cd /path/to/project
python skills/9020-meta-skill-evaluator/scripts/create_eval.py \
  --skill-name 4040-ui-standalone-prototyper
```

**输出：**
```
✅ 已创建评估文件: .skills_temp/9020-meta-skill-evaluator/evals/evals.json
```

#### 2.2 编辑测试用例

打开生成的 `evals.json`，填写真实测试场景：

```json
{
  "skill_name": "4040-ui-standalone-prototyper",
  "version": "1.0",
  "test_cases": [
    {
      "id": "test_01_login_page",
      "prompt": "生成一个极简风格的登录页面，包含用户名和密码输入框",
      "expected_triggers": true,
      "assertions": [],
      "notes": "测试基础页面生成能力"
    },
    {
      "id": "test_02_dashboard",
      "prompt": "帮我做一个数据仪表板，展示销售数据和图表",
      "expected_triggers": true,
      "assertions": [],
      "notes": "测试复杂布局和数据展示"
    },
    {
      "id": "test_03_read_file",
      "prompt": "读取 index.html 文件的内容",
      "expected_triggers": false,
      "assertions": [],
      "notes": "测试不应触发的场景（否定测试）"
    }
  ]
}
```

**测试用例设计原则：**
- 每个测试专注一个核心场景
- 使用真实用户语言（不是技术指令）
- 包含正向测试（应触发）和负向测试（不应触发）
- `id` 使用描述性命名（如 `test_01_login_page`）

### 步骤 3：首次评估运行（无断言）

```bash
python skills/9020-meta-skill-evaluator/scripts/run_evals.py \
  --eval-file .skills_temp/9020-meta-skill-evaluator/evals/evals.json \
  --parallel
```

**参数说明：**
- `--parallel`: 同时运行 with-skill 和 baseline 版本（对比测试）
- 不使用 `--parallel`: 只运行 with-skill 版本

**输出示例：**
```
🚀 开始评估 Skill: 4040-ui-standalone-prototyper
测试用例数量: 3
运行模式: 并行 (With-Skill + Baseline)

============================================================
迭代 1/1
============================================================

模式: With-Skill
Prompt: 生成一个极简风格的登录页面，包含用户名和密码输入框
============================================================

[模拟输出 - With-Skill 模式]
...

✅ 评估结果已保存: .skills_temp/9020-meta-skill-evaluator/results/eval_results_20240313_143022.json
```

#### 3.1 查看输出

```bash
cat .skills_temp/9020-meta-skill-evaluator/results/eval_results_20240313_143022.json
```

**重点关注：**
- `output` 字段：Skill 的实际输出
- `response_time`: 响应时间
- `with_skill`: true/false（区分 with-skill 和 baseline）

### 步骤 4：断言补充

基于步骤 3 的输出，为每个测试用例添加 2-3 个关键断言。

#### 4.1 分析输出特征

**示例输出（test_01_login_page）：**
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <title>登录</title>
  <style>...</style>
</head>
<body>
  <div class="login-container">
    <input type="text" placeholder="用户名">
    <input type="password" placeholder="密码">
    <button>登录</button>
  </div>
</body>
</html>
```

#### 4.2 编写断言

更新 `evals.json`:

```json
{
  "id": "test_01_login_page",
  "prompt": "生成一个极简风格的登录页面，包含用户名和密码输入框",
  "expected_triggers": true,
  "assertions": [
    {
      "type": "contains",
      "value": "<!DOCTYPE html>",
      "description": "包含 HTML5 文档声明"
    },
    {
      "type": "regex",
      "value": "<input[^>]*type=\"password\"",
      "description": "包含密码输入框"
    },
    {
      "type": "contains",
      "value": "登录",
      "description": "包含登录相关文案"
    },
    {
      "type": "response_time_lt",
      "value": 30,
      "description": "响应时间小于 30 秒"
    }
  ]
}
```

**参考：** `references/assertion_patterns.md` 获取更多断言模式。

### 步骤 5：完整评估运行

补充断言后，重新运行评估：

```bash
python skills/9020-meta-skill-evaluator/scripts/run_evals.py \
  --eval-file .skills_temp/9020-meta-skill-evaluator/evals/evals.json \
  --parallel \
  --iterations 3
```

**`--iterations 3`**: 每个测试用例运行 3 次，检测稳定性。

**输出示例：**
```
============================================================
评估摘要
============================================================

[With-Skill 模式]
  通过率: 8/9 (88.9%)
  平均响应时间: 12.34s

[Baseline 模式]
  通过率: 2/9 (22.2%)
  平均响应时间: 8.76s
```

### 步骤 6：结果分析

#### 6.1 生成聚合报告

```bash
python skills/9020-meta-skill-evaluator/scripts/benchmark_aggregator.py \
  --results-dir .skills_temp/9020-meta-skill-evaluator/results/
```

**输出：**
```
基准测试摘要
============================================================

总评估次数: 18

[With-Skill 模式]
  成功率: 88.9% (8/9)
  响应时间 (平均): 12.34s
  响应时间 (标准差): 1.23s
  稳定性: 稳定

[性能对比]
  响应时间改进: -40.9% (With-Skill 更慢，但功能更强)
```

#### 6.2 识别问题

**高优先级问题：**
- ❌ 任何测试用例通过率 < 100%（if iterations > 1）
- ❌ 应触发但未触发（False Negative）
- ❌ 不应触发但触发了（False Positive）

**中优先级问题：**
- ⚠️ 响应时间显著增加（> 50%）
- ⚠️ 稳定性标记为"不稳定"
- ⚠️ 断言间歇性失败

**低优先级问题：**
- 💡 输出质量可以改进（虽然通过断言）
- 💡 某些边缘情况未覆盖

### 步骤 7：Skill 改进

基于步骤 6 的问题，修改 SKILL.md 或脚本。

#### 7.1 常见改进类型

**问题 1：断言失败（功能缺失）**

**示例：** "包含登录按钮" 断言失败。

**分析：** SKILL.md 中未强调必须包含交互元素。

**修正：**
```markdown
# 在 SKILL.md 中添加
## 必需元素

所有生成的页面必须包含：
- 完整的 HTML5 结构
- 相关的交互元素（按钮、输入框等）
- 中文界面文案
```

**问题 2：触发不准确**

**示例：** "读取 HTML 文件" 误触发了生成 Skill。

**分析：** Description 过于宽泛。

**修正：** 执行步骤 8（触发器优化）。

**问题 3：性能问题**

**示例：** 响应时间从 10s 增加到 30s。

**分析：** 可能是新增了复杂处理逻辑。

**修正：**
- 检查是否有不必要的重复操作
- 考虑将耗时脚本优化或异步执行

#### 7.2 迭代测试

每次修改后，重新运行评估：

```bash
python skills/9020-meta-skill-evaluator/scripts/run_evals.py \
  --eval-file .skills_temp/9020-meta-skill-evaluator/evals/evals.json \
  --parallel \
  --iterations 1
```

**迭代循环：**
```
修改 SKILL.md → 运行评估 → 分析结果 → 继续修改
```

直到通过率达到目标（建议 ≥ 90%）。

### 步骤 8：触发器优化（可选）

如果发现触发不准确问题，运行优化流程：

```bash
python skills/9020-meta-skill-evaluator/scripts/optimize_description.py \
  --skill-name 4040-ui-standalone-prototyper \
  --iterations 5
```

**输出：**
```
🚀 开始优化 Skill: 4040-ui-standalone-prototyper

✅ 当前 description:
   [ID: 4040] 纯 HTML 单文件高保真原型生成器...

📝 生成触发测试查询...
✅ 触发测试查询已保存: .skills_temp/9020-meta-skill-evaluator/trigger_queries_4040-ui-standalone-prototyper.json

🔬 测试当前 description 性能...
   准确率: 75.0%

🎯 生成 5 个改进候选...

测试候选 1/5...
   准确率: 85.0%

...

推荐 Description (候选 3):
[ID: 4040] 快速生成可交互的 HTML 页面原型。
典型场景："做一个登录页"、"生成仪表板界面"、"创建落地页"。
输出为单文件 HTML，可直接在浏览器打开。

✅ 优化报告已保存: .skills_temp/9020-meta-skill-evaluator/optimization_report_4040-ui-standalone-prototyper.json
```

**后续步骤：**
1. 复制推荐的 Description
2. 更新 SKILL.md frontmatter
3. 重新运行评估验证改进

**详见：** `references/trigger_optimization.md`

### 步骤 9：基准测试

在 Skill 稳定后，建立性能基准：

```bash
# 运行多次迭代
python skills/9020-meta-skill-evaluator/scripts/run_evals.py \
  --eval-file .skills_temp/9020-meta-skill-evaluator/evals/evals.json \
  --parallel \
  --iterations 10

# 生成基准报告
python skills/9020-meta-skill-evaluator/scripts/benchmark_aggregator.py \
  --results-dir .skills_temp/9020-meta-skill-evaluator/results/ \
  --output baseline_v1.0.json
```

**保存基准：**
```bash
mv .skills_temp/9020-meta-skill-evaluator/results/baseline_v1.0.json \
   benchmarks/4040-v1.0-baseline.json
```

**用途：**
- 监控后续版本的性能变化
- 对比不同优化策略的效果
- 回归测试（确保改进未引入新问题）

### 步骤 10：报告生成

生成可视化 HTML 报告：

```bash
python skills/9020-meta-skill-evaluator/scripts/generate_review.py \
  --results-dir .skills_temp/9020-meta-skill-evaluator/results/ \
  --output skill_evaluation_report.html
```

**输出：**
```
✅ HTML 报告已生成: skill_evaluation_report.html

在浏览器中打开查看:
  file:///home/user/project/skill_evaluation_report.html
```

**报告内容：**
- 📊 性能摘要仪表盘
- 📝 每个测试用例的详细结果
- ✅/❌ 断言通过/失败状态
- 🔍 可展开的完整输出查看
- 📈 With-Skill vs Baseline 对比

**分享报告：**
- 发送给团队成员审查
- 附加到 Skill 的发布说明
- 作为 Skill 质量的证明

## 高级场景

### 场景 A：持续集成（CI）

在 CI 流程中自动运行评估：

```yaml
# .github/workflows/skill-test.yml
name: Skill Evaluation

on:
  push:
    paths:
      - 'skills/4040-ui-standalone-prototyper/**'

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Run evaluations
        run: |
          python skills/9020-meta-skill-evaluator/scripts/run_evals.py \
            --eval-file evals/4040-evals.json \
            --parallel
      - name: Upload results
        uses: actions/upload-artifact@v2
        with:
          name: eval-results
          path: .skills_temp/9020-meta-skill-evaluator/results/
```

### 场景 B：A/B 测试不同版本

对比两个 Skill 版本：

```bash
# 测试版本 A（当前）
git checkout main
python scripts/run_evals.py --eval-file evals.json --iterations 5

# 保存结果
mv .skills_temp/9020-meta-skill-evaluator/results \
   .skills_temp/9020-meta-skill-evaluator/results_version_a

# 测试版本 B（新版本）
git checkout feature/improved-styles
python scripts/run_evals.py --eval-file evals.json --iterations 5

mv .skills_temp/9020-meta-skill-evaluator/results \
   .skills_temp/9020-meta-skill-evaluator/results_version_b

# 对比基准数据
python scripts/benchmark_aggregator.py --results-dir results_version_a --output benchmark_a.json
python scripts/benchmark_aggregator.py --results-dir results_version_b --output benchmark_b.json
```

### 场景 C：压力测试

测试 Skill 在高负载下的表现：

```bash
# 创建大量测试用例
python scripts/create_eval.py --skill-name 4040-ui-standalone-prototyper

# 编辑 evals.json，添加 50+ 测试用例

# 运行压力测试
python scripts/run_evals.py \
  --eval-file evals.json \
  --iterations 3 \
  --parallel
```

## 故障排查

### 问题 1：评估脚本失败

**错误：** `ModuleNotFoundError: No module named 'XXX'`

**解决：**
```bash
pip install -r requirements.txt  # 如果有的话
```

### 问题 2：结果文件为空

**错误：** `❌ 未找到评估结果文件`

**解决：**
```bash
# 检查结果目录是否存在
ls -la .skills_temp/9020-meta-skill-evaluator/results/

# 检查是否有权限问题
chmod -R 755 .skills_temp/
```

### 问题 3：断言全部失败

**错误：** 所有断言都显示 "failed"

**解决：**
1. 检查断言的 `value` 是否与实际输出匹配
2. 查看完整输出，确认 Skill 是否正常工作
3. 逐个测试断言，确定哪个有问题

### 问题 4：触发优化无效

**错误：** 优化后准确率仍然很低

**解决：**
1. 检查测试查询是否真实反映用户表达
2. 确认 Skill 本身功能正常
3. 考虑是否与其他 Skill 功能重叠

## 最佳实践总结

✅ **DO:**
- 从简单测试用例开始，逐步增加复杂度
- 首次运行不加断言，观察实际行为
- 每次修改后重新运行评估
- 保存每个版本的基准数据
- 定期更新测试用例（覆盖新功能）

❌ **DON'T:**
- 不要一次性编写太多断言（容易过拟合）
- 不要忽略 baseline 对比（了解 Skill 真正价值）
- 不要只关注通过率（响应时间和稳定性同样重要）
- 不要过早优化（先确保功能正确）

## 参考资料

- `references/assertion_patterns.md` - 断言编写指南
- `references/trigger_optimization.md` - 触发器优化策略
- `assets/eval_template.json` - 评估文件模板

---

**记住：** 评估不是一次性任务，而是持续的改进过程。每次评估都是学习 Skill 行为、发现问题、验证改进的机会。
