#!/bin/bash
# ========== Linux/macOS 系统检测脚本 ==========
# Bash 脚本 - 开发环境批量检测

echo "========== 系统信息 =========="
uname -a
cat /etc/os-release 2>/dev/null || sw_vers 2>/dev/null

echo -e "\n========== 编程语言 =========="
python --version 2>&1 || python3 --version 2>&1 || echo "未安装"
node --version 2>&1 || echo "未安装"
java -version 2>&1 || echo "未安装"
javac -version 2>&1 || echo "未安装"
go version 2>&1 || echo "未安装"
rustc --version 2>&1 || echo "未安装"

echo -e "\n========== 包管理器 =========="
pip --version 2>&1 || pip3 --version 2>&1 || echo "未安装"
npm --version 2>&1 || echo "未安装"
yarn --version 2>&1 || echo "未安装"
pnpm --version 2>&1 || echo "未安装"
mvn --version 2>&1 || echo "未安装"
gradle --version 2>&1 || echo "未安装"
cargo --version 2>&1 || echo "未安装"

echo -e "\n========== 核心工具 =========="
git --version 2>&1 || echo "未安装"
docker --version 2>&1 || echo "未安装"

echo -e "\n========== Python数据库库 =========="
pip show pymysql 2>&1 || pip3 show pymysql 2>&1 || echo "未安装"
pip show mysql-connector-python 2>&1 || pip3 show mysql-connector-python 2>&1 || echo "未安装"
pip show psycopg2 2>&1 || pip3 show psycopg2 2>&1 || echo "未安装"
pip show psycopg2-binary 2>&1 || pip3 show psycopg2-binary 2>&1 || echo "未安装"
pip show pymongo 2>&1 || pip3 show pymongo 2>&1 || echo "未安装"
pip show redis 2>&1 || pip3 show redis 2>&1 || echo "未安装"
pip show elasticsearch 2>&1 || pip3 show elasticsearch 2>&1 || echo "未安装"

echo -e "\n========== Node.js数据库库（全局） =========="
npm list -g mysql --depth=0 2>&1 || echo "未安装"
npm list -g mysql2 --depth=0 2>&1 || echo "未安装"
npm list -g pg --depth=0 2>&1 || echo "未安装"
npm list -g mongodb --depth=0 2>&1 || echo "未安装"
npm list -g redis --depth=0 2>&1 || echo "未安装"
npm list -g @elastic/elasticsearch --depth=0 2>&1 || echo "未安装"

echo -e "\n========== 系统级数据库客户端 =========="
mysql --version 2>&1 || echo "未安装"
psql --version 2>&1 || echo "未安装"

echo -e "\n========== 检测完成 =========="
