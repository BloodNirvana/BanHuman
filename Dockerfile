FROM python:3.10-slim

# 设置工作目录
WORKDIR /app

# 复制依赖文件
COPY requirements.txt .

# 安装系统依赖和Python包
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r requirements.txt

# 复制项目文件
COPY . .

# 创建非root用户以增强安全性
RUN useradd --create-home --shell /bin/bash app && chown -R app:app /app
USER app

# 暴露端口
EXPOSE 8000

# 运行应用（跳过数据生成步骤 generator.py）
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]