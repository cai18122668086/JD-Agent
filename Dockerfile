FROM python:3.10-slim

WORKDIR /app

# 先拷依赖清单并安装，利用 Docker 层缓存；用阿里云镜像 + 超时重试
COPY requirements.txt .
RUN pip install --no-cache-dir --timeout 120 --retries 8 \
    -i https://mirrors.aliyun.com/pypi/simple -r requirements.txt

# 再拷源码（.dockerignore 已排除 .env/inputs 等敏感与无关文件）
COPY . .

EXPOSE 8000

# 入口：起 FastAPI 服务
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
