# 短视频文案分析助手 - 网站版

基于游资视角的短视频文案智能评分与优化建议系统，支持内外网访问。

## 功能特点

- 🌐 **网站部署** - FastAPI + HTML，可部署到服务器
- 🔐 **用户登录** - 支持多用户登录认证
- 📊 **四维度评分** - 完播与结构设计、专业逻辑、人设与文风、合规安全
- 🔍 **自动检测违规** - 荐股代码、承诺收益、诱导交易、敏感词
- 🤖 **AI深度分析** - 调用DeepSeek API生成优化建议和改写版
- 📜 **历史记录** - SQLite数据库存储分析历史

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API Key

编辑 `.env` 文件：

```env
DEEPSEEK_API_KEY=你的API密钥
```

### 3. 运行服务

```bash
python main.py
```

或使用 uvicorn：

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. 访问网站

- 本地访问：http://localhost:8000
- 局域网访问：http://你的IP:8000
- 外网访问：需配置域名和HTTPS

## 默认账号

- 用户名：`admin`
- 密码：`admin123`

## 部署到服务器

### 使用 systemd 服务（Linux）

创建服务文件 `/etc/systemd/system/video-scorer.service`：

```ini
[Unit]
Description=Video Script Scorer
After=network.target

[Service]
User=www-data
WorkingDirectory=/path/to/video_script_scorer
ExecStart=/path/to/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable video-scorer
sudo systemctl start video-scorer
```

### 使用 Nginx 反向代理

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 使用 HTTPS

使用 Let's Encrypt 免费证书：

```bash
sudo apt install certbot
sudo certbot --nginx -d your-domain.com
```

## 项目结构

```
video_script_scorer/
├── main.py              # FastAPI 后端服务
├── scorer.py            # 打分引擎
├── analyzer.py          # DeepSeek API 调用
├── database.py          # SQLite 历史记录
├── rules.py             # 打分规则配置
├── templates/
│   ├── index.html       # 主页面
│   └── login.html       # 登录页面
├── static/              # 静态资源目录
├── requirements.txt     # 依赖包
├── .env                 # 环境变量配置
└── README.md            # 使用说明
```

## API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/` | GET | 主页面（需登录） |
| `/login` | GET | 登录页面 |
| `/api/login` | POST | 用户登录 |
| `/api/logout` | POST | 用户登出 |
| `/api/analyze` | POST | 分析文案 |
| `/api/history` | GET | 获取历史记录 |

## 评分维度

| 维度 | 权重 | 说明 |
|------|------|------|
| 完播与结构设计 | 25% | 钩子设计、时长适配、结构递进、人设贯穿、互动引导、节奏把控 |
| 专业逻辑 | 25% | 短线逻辑自洽、表达准确性、事实核查 |
| 人设与文风 | 25% | 人设立体感、语言亲和力、犀利程度 |
| 合规安全 | 25% | 严禁荐股、禁止承诺收益、禁诱导交易、敏感词规避 |

## 合规规则

| 违规项 | 扣分 | 严重程度 |
|--------|------|----------|
| 出现股票代码/个股名称 | -30分 | 高风险 |
| 承诺收益（必涨/翻倍/稳赚） | -25分 | 高风险 |
| 诱导交易（一起上车/跟上） | -20分 | 中风险 |
| 敏感词（老鼠仓/杀猪盘等） | -15分 | 中风险 |
