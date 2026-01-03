"""
银行服务业务逻辑
"""
import json
import os
from typing import List, Optional
from datetime import datetime
from models import Account, Transaction, TransactionType, TransferRequest
import uuid


class BankService:
    """银行服务类"""
    
    def __init__(self, data_file: str = "data/accounts.json"):
        self.data_file = data_file
        self._ensure_data_dir()
        self._initialize_accounts()
    
    def _ensure_data_dir(self):
        """确保数据目录存在"""
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
    
    def _initialize_accounts(self):
        """初始化账户数据"""
        if not os.path.exists(self.data_file):
            # 创建示例账户
            default_account = Account(
                account_id="user001",
                account_name="张三",
                balance=10000.0,
                transactions=[
                    Transaction(
                        id=str(uuid.uuid4()),
                        type=TransactionType.DEPOSIT,
                        amount=10000.0,
                        description="初始存款",
                        timestamp=datetime.now()
                    )
                ]
            )
            self._save_accounts({"user001": default_account.model_dump()})
    
    def _load_accounts(self) -> dict:
        """加载账户数据"""
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # 转换嵌套的字典为Account对象
                accounts = {}
                for account_id, account_data in data.items():
                    # 处理transactions中的timestamp字段（从字符串转换为datetime）
                    if 'transactions' in account_data:
                        for trans in account_data['transactions']:
                            if isinstance(trans.get('timestamp'), str):
                                try:
                                    # 尝试解析ISO格式的时间戳
                                    timestamp_str = trans['timestamp']
                                    # 处理不同的时间格式
                                    if 'T' in timestamp_str:
                                        # ISO格式: 2024-01-01T12:00:00 或 2024-01-01T12:00:00.123456
                                        if '+' in timestamp_str or timestamp_str.endswith('Z'):
                                            timestamp_str = timestamp_str.replace('Z', '+00:00')
                                        trans['timestamp'] = datetime.fromisoformat(timestamp_str)
                                    else:
                                        # 简单格式: 2024-01-01 12:00:00
                                        trans['timestamp'] = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
                                except Exception as e:
                                    # 如果解析失败，使用当前时间
                                    trans['timestamp'] = datetime.now()
                    accounts[account_id] = Account(**account_data)
                return accounts
        return {}
    
    def _save_accounts(self, accounts_dict: dict):
        """保存账户数据"""
        # 转换Account对象为字典
        accounts_data = {}
        for account_id, account in accounts_dict.items():
            if isinstance(account, Account):
                accounts_data[account_id] = account.model_dump()
            else:
                accounts_data[account_id] = account
        
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(accounts_data, f, ensure_ascii=False, indent=2, default=str)
    
    def get_account(self, account_id: str) -> Optional[Account]:
        """获取账户信息"""
        accounts = self._load_accounts()
        return accounts.get(account_id)
    
    def get_balance(self, account_id: str) -> Optional[float]:
        """查询账户余额"""
        account = self.get_account(account_id)
        return account.balance if account else None
    
    def get_transactions(self, account_id: str, limit: int = 10) -> List[Transaction]:
        """获取交易历史"""
        account = self.get_account(account_id)
        if not account:
            return []
        
        # 按时间倒序排列，返回最近的交易
        transactions = sorted(
            account.transactions,
            key=lambda x: x.timestamp,
            reverse=True
        )
        return transactions[:limit]
    
    def transfer(self, from_account_id: str, request: TransferRequest) -> dict:
        """执行转账"""
        accounts = self._load_accounts()
        
        from_account = accounts.get(from_account_id)
        to_account = accounts.get(request.to_account)
        
        if not from_account:
            return {"success": False, "message": "源账户不存在"}
        
        if not to_account:
            # 创建目标账户（如果不存在）
            to_account = Account(
                account_id=request.to_account,
                account_name=request.to_account,
                balance=0.0,
                transactions=[]
            )
            accounts[request.to_account] = to_account
        
        if from_account.balance < request.amount:
            return {"success": False, "message": "余额不足"}
        
        if request.amount <= 0:
            return {"success": False, "message": "转账金额必须大于0"}
        
        # 创建交易记录
        transaction_id = str(uuid.uuid4())
        timestamp = datetime.now()
        
        # 转出交易
        from_transaction = Transaction(
            id=transaction_id,
            type=TransactionType.TRANSFER,
            amount=-request.amount,
            from_account=from_account_id,
            to_account=request.to_account,
            description=f"转账给{request.to_account}: {request.description}",
            timestamp=timestamp
        )
        
        # 转入交易
        to_transaction = Transaction(
            id=transaction_id,
            type=TransactionType.TRANSFER,
            amount=request.amount,
            from_account=from_account_id,
            to_account=request.to_account,
            description=f"从{from_account_id}收款: {request.description}",
            timestamp=timestamp
        )
        
        # 更新余额和交易记录
        from_account.balance -= request.amount
        from_account.transactions.append(from_transaction)
        
        to_account.balance += request.amount
        to_account.transactions.append(to_transaction)
        
        # 保存
        accounts[from_account_id] = from_account
        accounts[request.to_account] = to_account
        self._save_accounts(accounts)
        
        return {
            "success": True,
            "message": f"转账成功！转账金额：{request.amount}元",
            "balance": from_account.balance
        }

