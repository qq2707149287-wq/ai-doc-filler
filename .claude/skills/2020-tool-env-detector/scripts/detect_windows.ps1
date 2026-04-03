# ========== Windows 系统检测脚本 ==========
# PowerShell 脚本 - 开发环境批量检测

Write-Host "========== 系统信息 ==========" -ForegroundColor Cyan
systeminfo | findstr /B /C:"OS Name" /C:"OS Version" /C:"System Type"

Write-Host "`n========== 编程语言 ==========" -ForegroundColor Cyan
python --version 2>&1
node --version 2>&1
java -version 2>&1
javac -version 2>&1
go version 2>&1
rustc --version 2>&1

Write-Host "`n========== 包管理器 ==========" -ForegroundColor Cyan
pip --version 2>&1
npm --version 2>&1
yarn --version 2>&1
pnpm --version 2>&1
mvn --version 2>&1
gradle --version 2>&1
cargo --version 2>&1

Write-Host "`n========== 核心工具 ==========" -ForegroundColor Cyan
git --version 2>&1
docker --version 2>&1

Write-Host "`n========== Python数据库库 ==========" -ForegroundColor Cyan
pip show pymysql 2>&1
pip show mysql-connector-python 2>&1
pip show psycopg2 2>&1
pip show psycopg2-binary 2>&1
pip show pymongo 2>&1
pip show redis 2>&1
pip show elasticsearch 2>&1

Write-Host "`n========== Node.js数据库库（全局） ==========" -ForegroundColor Cyan
npm list -g mysql --depth=0 2>&1
npm list -g mysql2 --depth=0 2>&1
npm list -g pg --depth=0 2>&1
npm list -g mongodb --depth=0 2>&1
npm list -g redis --depth=0 2>&1
npm list -g @elastic/elasticsearch --depth=0 2>&1

Write-Host "`n========== 系统级数据库客户端 ==========" -ForegroundColor Cyan
mysql --version 2>&1
psql --version 2>&1

Write-Host "`n========== 检测完成 ==========" -ForegroundColor Green
