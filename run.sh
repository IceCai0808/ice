#!/bin/bash

# 短视频文案分析助手 启动脚本

echo "🎬 短视频文案分析助手"
echo "========================"

# 检查依赖
if ! pip show fastapi > /dev/null 2>&1; then
    echo "📦 正在安装依赖..."
    pip install -r requirements.txt
fi

# 检查API Key
if ! grep -q "DEEPSEEK_API_KEY=sk-" .env 2>/dev/null; then
    echo "⚠️  请在 .env 文件中配置 DEEPSEEK_API_KEY"
fi

# 启动服务
echo ""
echo "🚀 正在启动服务..."
echo "📍 访问地址: http://localhost:8000"
echo ""

uvicorn main:app --host 0.0.0.0 --port 8000 --reload
