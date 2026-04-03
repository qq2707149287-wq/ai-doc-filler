# 版本解析规则参考

本文档提供详细的版本号提取和状态判断规则，用于解析开发环境检测命令的输出。

## 版本号提取规则

### Python 库（pip show 输出）

**输出格式示例：**
```
Name: pymysql
Version: 1.1.0
Summary: Pure Python MySQL Driver
Home-page: https://github.com/PyMySQL/PyMySQL/
Author: yutaka.matsubara
```

**提取规则：**
- 提取 `Version:` 字段的值
- 去除前后空格
- 示例：`Version: 1.1.0` → `1.1.0`

### Node.js 库（npm list 输出）

**输出格式示例：**
```
C:\Users\Admin\AppData\Roaming\npm
└── mysql2@3.6.5
```

**提取规则：**
- 提取包名后的 `@版本号`
- 格式：`包名@版本号`
- 示例：`mysql2@3.6.5` → `3.6.5`

### 系统工具（--version 输出）

**输出格式示例：**
```
Python 3.11.5
node v20.10.0
git version 2.42.0
```

**提取规则：**
- 使用正则表达式提取版本号：`\d+\.\d+(\.\d+)?`
- 去除 `v` 等前缀
- 统一格式为：`主版本.次版本.修订版本`

## 状态判断规则

### ✅ 已安装

**判断条件：**

1. **pip show 输出**
   - 包含 `Name:` 和 `Version:` 字段
   - 无 "WARNING: Package(s) not found" 错误

2. **npm list 输出**
   - 包含 `包名@版本号` 格式
   - 不是 `(empty)` 或错误信息

3. **命令行工具**
   - 命令执行成功（退出码 0）
   - 输出包含版本号信息

### ❌ 未安装

**判断条件：**

1. **pip show 输出**
   - 包含 "WARNING: Package(s) not found"
   - 或命令执行失败

2. **npm list 输出**
   - 输出 `(empty)`
   - 或包含错误信息

3. **命令行工具**
   - 命令不存在（"command not found"）
   - 或输出包含 "未安装"、"not recognized" 等关键词

## 包管理器关联规则

| 编程语言 | 包管理器 |
|---------|---------|
| Python | pip |
| Node.js | npm, yarn, pnpm |
| Java | maven, gradle |
| Rust | cargo |

## 数据库库分类规则

### MySQL 类
- **Python**: pymysql, mysql-connector-python
- **Node.js**: mysql, mysql2

### PostgreSQL 类
- **Python**: psycopg2, psycopg2-binary
- **Node.js**: pg

### MongoDB 类
- **Python**: pymongo
- **Node.js**: mongodb

### Redis 类
- **Python**: redis
- **Node.js**: redis

### Elasticsearch 类
- **Python**: elasticsearch
- **Node.js**: @elastic/elasticsearch

## 自信心评估示例

### 高信心场景（90%+）
```
# pip show 输出
Name: pymysql
Version: 1.1.0
```
→ 结构化输出，直接提取 `Version` 字段

### 中信心场景（60-90%）
```
# npm list 输出
└── mysql2@3.6.5
```
→ 需要解析格式，但模式固定

### 低信心场景（<60%）
```
# 错误输出
'python' is not recognized as an internal or external command
```
→ 快速识别为未安装，无需深度解析
