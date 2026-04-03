# 断言编写模式与最佳实践

## 核心原则

### 1. 验证行为，而非具体输出

❌ **过拟合示例：**
```json
{
  "type": "contains",
  "value": "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n  <meta charset=\"UTF-8\">",
  "description": "精确匹配 HTML 头部"
}
```

✅ **正确示例：**
```json
{
  "type": "contains",
  "value": "<!DOCTYPE html>",
  "description": "包含 HTML5 文档声明"
}
```

**理由：** 断言应验证关键特征，而不是精确的格式细节。空格、换行、属性顺序可能变化，但核心行为不变。

### 2. 关注关键不变量

对于 UI 原型生成 Skill，关键不变量包括：
- ✅ 生成完整的 HTML 结构
- ✅ 包含用户请求的功能元素
- ✅ 使用指定的样式框架
- ✅ 界面文字为中文

❌ **不要验证：**
- 具体的 CSS 类名
- HTML 标签的具体顺序
- 注释内容
- 空白字符的精确匹配

### 3. 分层断言策略

**Level 1 - 基础结构（必需）：**
```json
[
  {
    "type": "contains",
    "value": "<!DOCTYPE html>",
    "description": "包含 HTML 文档声明"
  },
  {
    "type": "length_gt",
    "value": 1000,
    "description": "输出长度大于 1000 字符（非空输出）"
  }
]
```

**Level 2 - 功能验证（核心）：**
```json
[
  {
    "type": "regex",
    "value": "<(button|input|form)",
    "description": "包含交互元素（按钮/输入框/表单）"
  },
  {
    "type": "contains",
    "value": "登录",
    "description": "包含登录相关功能"
  }
]
```

**Level 3 - 质量检查（可选）：**
```json
[
  {
    "type": "not_contains",
    "value": "TODO",
    "description": "不包含未完成的占位符"
  },
  {
    "type": "response_time_lt",
    "value": 30,
    "description": "响应时间小于 30 秒"
  }
]
```

## 常见断言模式

### 模式 1：内容包含检查

```json
{
  "type": "contains",
  "value": "目标字符串",
  "description": "描述为什么需要这个内容"
}
```

**适用场景：**
- 验证关键功能词汇（如"登录"、"注册"）
- 检查必需的 HTML 标签
- 确认使用了指定框架（如 "tailwindcss"）

**最佳实践：**
- 使用最短的唯一标识符
- 避免包含可变部分（如时间戳、ID）

### 模式 2：正则表达式匹配

```json
{
  "type": "regex",
  "value": "https://[a-z0-9.-]+\\.oss-cn-[a-z]+\\.aliyuncs\\.com",
  "description": "使用 OSS CDN 资源"
}
```

**适用场景：**
- 验证 URL 格式
- 检查模式化的内容（如邮箱、电话）
- 灵活匹配变化的值

**注意事项：**
- 正则需要转义（JSON 字符串中 `\` 要写成 `\\`）
- 不要过于复杂（保持可读性）

### 模式 3：否定检查

```json
{
  "type": "not_contains",
  "value": "错误",
  "description": "输出不包含错误提示"
}
```

**适用场景：**
- 确保没有错误信息
- 验证不使用禁止的库/方法
- 检查清理了调试内容

### 模式 4：长度验证

```json
{
  "type": "length_gt",
  "value": 5000,
  "description": "生成了完整的页面（非空或截断）"
}
```

**适用场景：**
- 防止空输出
- 确保输出完整性
- 检测截断问题

### 模式 5：性能断言

```json
{
  "type": "response_time_lt",
  "value": 45,
  "description": "响应时间在可接受范围内"
}
```

**适用场景：**
- 监控性能退化
- 确保用户体验
- 对比不同版本

## 断言编写工作流

### 第一次运行：无断言

```json
{
  "id": "test_01",
  "prompt": "生成一个极简风格的登录页面",
  "expected_triggers": true,
  "assertions": []
}
```

**目的：** 观察实际输出，理解 Skill 的行为模式。

### 第二次迭代：添加基础断言

基于第一次的输出，添加 2-3 个关键断言：

```json
{
  "assertions": [
    {
      "type": "contains",
      "value": "<!DOCTYPE html>",
      "description": "生成完整 HTML 文档"
    },
    {
      "type": "regex",
      "value": "<(button|input)[^>]*登录",
      "description": "包含登录按钮或输入框"
    },
    {
      "type": "response_time_lt",
      "value": 30,
      "description": "响应时间合理"
    }
  ]
}
```

### 第三次迭代：泛化经验

如果发现某个断言在多个测试用例中失败，考虑：
1. 断言是否过于严格？
2. Skill 行为是否需要修正？
3. 是否应该从"必需"降级为"可选"？

## 反面模式（避免）

### ❌ 反面模式 1：过度具体化

```json
{
  "type": "contains",
  "value": "<div class=\"flex items-center justify-center min-h-screen bg-gray-100\">",
  "description": "精确匹配容器结构"
}
```

**问题：** 微小的 CSS 变化会导致断言失败，但功能未受影响。

### ❌ 反面模式 2：依赖输出顺序

```json
{
  "type": "regex",
  "value": "<head>.*<title>.*<style>",
  "description": "title 必须在 style 之前"
}
```

**问题：** HTML 中标签顺序通常不影响功能，断言不应强制特定顺序。

### ❌ 反面模式 3：测试实现细节

```json
{
  "type": "contains",
  "value": "function handleLogin()",
  "description": "包含 handleLogin 函数"
}
```

**问题：** 函数名是实现细节，只要登录功能正常即可。

### ❌ 反面模式 4：冗余断言

```json
[
  {"type": "contains", "value": "登录", "description": "包含登录"},
  {"type": "contains", "value": "登", "description": "包含登字"},
  {"type": "regex", "value": "登.*录", "description": "匹配登录"}
]
```

**问题：** 三个断言验证同一件事，保留最精确的一个即可。

## 边缘情况处理

### 场景 1：部分功能可选

```json
{
  "id": "test_optional_feature",
  "prompt": "生成一个登录页面，如果可以的话加上记住我功能",
  "assertions": [
    {
      "type": "contains",
      "value": "登录",
      "description": "必需：包含登录功能"
    }
  ],
  "notes": "记住我功能为可选，不强制断言"
}
```

### 场景 2：多种正确答案

```json
{
  "type": "regex",
  "value": "(tailwindcss|bootstrap|custom-css)",
  "description": "使用任意合法的 CSS 框架"
}
```

### 场景 3：否定测试

```json
{
  "id": "test_should_not_trigger",
  "prompt": "读取这个 HTML 文件的内容",
  "expected_triggers": false,
  "assertions": [
    {
      "type": "not_contains",
      "value": "<!DOCTYPE html>",
      "description": "不应生成新的 HTML（应该只读取）"
    }
  ]
}
```

## 迭代改进策略

### 识别脆弱断言

如果断言在多次运行中不稳定通过：
1. 检查是否依赖了非确定性输出
2. 考虑放宽匹配条件
3. 评估是否真正重要

### 从失败中学习

**失败模式分析：**
- 如果同类断言在多个测试中失败 → Skill 可能有问题
- 如果只在特定测试中失败 → 断言可能过于严格
- 如果间歇性失败 → 可能是性能或超时问题

**改进循环：**
```
运行测试 → 分析失败 → 泛化模式 → 更新 Skill/断言 → 重新测试
```

## 总结清单

编写断言时，问自己：

- [ ] 这个断言验证的是行为还是实现细节？
- [ ] 如果输出格式略有变化（但功能正常），断言会失败吗？
- [ ] 这个断言是"必需"还是"最好有"？
- [ ] 我能用更简单的方式验证同样的事情吗？
- [ ] 这个断言在 10 次运行中都会稳定通过吗？
- [ ] 断言失败时，我能快速定位问题原因吗？

**记住：** 好的断言是精准的、稳定的、有意义的。少即是多。
