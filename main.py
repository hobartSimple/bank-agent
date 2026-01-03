"""
FastAPI主应用
"""
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from models import ChatRequest, TransferRequest
from agent import BankAgent
from bank_service import BankService
import os

app = FastAPI(title="银行智能体应用", version="1.0.0")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件服务
static_dir = "static"
if not os.path.exists(static_dir):
    os.makedirs(static_dir)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# 初始化服务
bank_agent = BankAgent()
bank_service = BankService()


@app.get("/")
async def read_root():
    """返回主页"""
    return FileResponse(os.path.join(static_dir, "index.html"))


@app.post("/api/chat")
async def chat(request: ChatRequest):
    """聊天接口"""
    try:
        response = await bank_agent.process_with_ai(request)
        return {
            "success": True,
            "message": response
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/account/{account_id}")
async def get_account(account_id: str):
    """获取账户信息"""
    account = bank_service.get_account(account_id)
    if not account:
        raise HTTPException(status_code=404, detail="账户不存在")
    return {
        "success": True,
        "account": account.model_dump()
    }


@app.get("/api/account/{account_id}/balance")
async def get_balance(account_id: str):
    """获取账户余额"""
    balance = bank_service.get_balance(account_id)
    if balance is None:
        raise HTTPException(status_code=404, detail="账户不存在")
    return {
        "success": True,
        "balance": balance
    }


@app.get("/api/account/{account_id}/transactions")
async def get_transactions(account_id: str, limit: int = 10):
    """获取交易记录"""
    transactions = bank_service.get_transactions(account_id, limit)
    return {
        "success": True,
        "transactions": [t.model_dump() for t in transactions]
    }


@app.post("/api/account/{account_id}/transfer")
async def transfer(account_id: str, request: TransferRequest):
    """执行转账"""
    result = bank_service.transfer(account_id, request)
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("message"))
    return result


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

