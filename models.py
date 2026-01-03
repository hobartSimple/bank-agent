"""
数据模型定义
"""
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from enum import Enum


class TransactionType(str, Enum):
    """交易类型"""
    DEPOSIT = "deposit"  # 存款
    WITHDRAW = "withdraw"  # 取款
    TRANSFER = "transfer"  # 转账


class Transaction(BaseModel):
    """交易记录模型"""
    id: str
    type: TransactionType
    amount: float
    from_account: Optional[str] = None
    to_account: Optional[str] = None
    description: str
    timestamp: datetime


class Account(BaseModel):
    """账户模型"""
    account_id: str
    account_name: str
    balance: float
    transactions: List[Transaction] = []


class TransferRequest(BaseModel):
    """转账请求模型"""
    to_account: str
    amount: float
    description: Optional[str] = "转账"


class ChatMessage(BaseModel):
    """聊天消息模型"""
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    """聊天请求模型"""
    message: str
    account_id: Optional[str] = "user001"

