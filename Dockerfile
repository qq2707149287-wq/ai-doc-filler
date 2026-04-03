# ============================================
# AI Doc Filler - 统一 Dockerfile
# 用于 Coolify 单容器部署
# ============================================

# -------- 构建阶段 --------
FROM node:20-alpine AS frontend-build

WORKDIR /app
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ .
RUN npm run build

# -------- 后端阶段 --------
FROM python:3.11-slim AS backend-build

WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# -------- 最终阶段 --------
FROM python:3.11-slim

WORKDIR /app

# 安装 nginx 和 npm
RUN apt-get update && apt-get install -y --no-install-recommends \
    nginx \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制后端文件
COPY --from=backend-build /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY backend/ ./backend/
COPY --from=frontend-build /app/dist ./frontend/dist
COPY nginx.conf /etc/nginx/nginx.conf

# 创建目录
RUN mkdir -p /app/data /app/temp /app/logs

# 环境变量
ENV PYTHONUNBUFFERED=1
ENV PORT=8000

# 暴露端口
EXPOSE 8000 80

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 启动命令：启动 uvicorn 后端和 nginx 前端
CMD sh -c "\
    cd /app && \
    nohup uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 > /app/logs/backend.log 2>&1 & \
    nginx -g 'daemon off;' \
    "
