# ============================================
# AI Doc Filler - 完整版 Dockerfile
# 用于 Coolify 单容器部署（前后端+Nginx）
# ============================================

FROM python:3.11-slim

WORKDIR /app

# ============================================
# 阶段1: 构建前端
# ============================================
FROM node:18-slim AS frontend-builder

WORKDIR /app/frontend

# 复制前端代码
COPY frontend/package*.json ./
RUN npm ci --legacy-peer-deps

COPY frontend/ ./
RUN npm run build

# ============================================
# 阶段2: 主镜像
# ============================================
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    nginx \
    && rm -rf /var/lib/apt/lists/*

# 复制 requirements 并安装 Python 依赖
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制 nginx 配置
COPY nginx.conf /etc/nginx/nginx.conf

# 复制后端代码
COPY backend/ ./backend/

# 从前端构建阶段复制 dist 目录
COPY --from=frontend-builder /app/frontend/dist /app/frontend/dist

# 创建必要的目录
RUN mkdir -p /app/data /app/temp /app/logs

# 设置环境变量
ENV PYTHONUNBUFFERED=1
ENV PORT=8000
# 设置默认的 OpenRouter API Key（生产环境需要在 Coolify 中覆盖）
ENV OPENROUTER_API_KEY=${OPENROUTER_API_KEY:-sk-demo-key-for-testing}

# 暴露端口
EXPOSE 8000 80

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 启动命令：先启动后端，等待一下，再启动 nginx
CMD ["sh", "-c", "cd /app && nohup uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 > /app/logs/backend.log 2>&1 & sleep 3 && nginx -g 'daemon off;'"]
