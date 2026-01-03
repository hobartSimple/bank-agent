# 银行智能体应用 (Bank Agent)

一个基于MVP方法的银行场景智能体应用，使用AI技术提供自然语言交互的银行服务。

## 功能特性

- 🤖 AI智能体对话：自然语言查询银行信息
- 💰 账户余额查询
- 📊 交易历史查询
- 🔄 转账功能
- 💬 实时聊天界面

## 技术栈

- 后端：FastAPI + Python
- AI：OpenAI API
- 前端：HTML + JavaScript
- 数据存储：JSON文件（MVP阶段）

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量（可选）

如果需要使用OpenAI的AI能力，创建 `.env` 文件：

```env
OPENAI_API_KEY=your_openai_api_key_here
```

**注意**：如果不配置OpenAI API Key，系统会使用内置的规则引擎处理用户请求，仍然可以正常工作，但AI对话能力会受限。

### 3. 启动服务

```bash
python main.py
```

### 4. 访问应用

打开浏览器访问：http://localhost:8000

## 使用示例

- "我的账户余额是多少？"
- "查看最近的交易记录"
- "我要转账100元给张三"
- "帮我查询账户信息"

## 项目结构

```
bank-agent/
├── main.py              # FastAPI主应用
├── agent.py            # AI智能体逻辑
├── bank_service.py     # 银行服务业务逻辑
├── models.py           # 数据模型
├── data/               # 数据存储目录
├── static/             # 静态文件（前端）
├── requirements.txt    # Python依赖
└── README.md          # 项目说明
```

