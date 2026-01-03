"""
AI智能体逻辑
"""
import os
from typing import Optional
from dotenv import load_dotenv
from bank_service import BankService
from models import ChatRequest, TransferRequest

load_dotenv()


class BankAgent:
    """银行智能体类"""
    
    def __init__(self):
        self.bank_service = BankService()
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
    
    def _get_account_context(self, account_id: str) -> str:
        """获取账户上下文信息"""
        account = self.bank_service.get_account(account_id)
        if not account:
            return f"账户 {account_id} 不存在"
        
        balance = account.balance
        transactions = self.bank_service.get_transactions(account_id, limit=5)
        
        context = f"""
账户信息：
- 账户ID: {account.account_id}
- 账户名称: {account.account_name}
- 当前余额: {balance} 元

最近交易记录（最多5条）：
"""
        for trans in transactions:
            context += f"- {trans.timestamp.strftime('%Y-%m-%d %H:%M:%S')} | {trans.type} | {trans.amount} 元 | {trans.description}\n"
        
        return context
    
    def process_message(self, request: ChatRequest) -> str:
        """处理用户消息"""
        message = request.message.lower().strip()
        account_id = request.account_id
        
        # 简单的意图识别和动作执行
        if "余额" in message or "余额多少" in message or "有多少钱" in message:
            balance = self.bank_service.get_balance(account_id)
            if balance is not None:
                return f"您的账户余额是 {balance} 元。"
            else:
                return "抱歉，无法查询到您的账户信息。"
        
        elif "交易" in message or "记录" in message or "流水" in message:
            transactions = self.bank_service.get_transactions(account_id)
            if not transactions:
                return "您暂时没有交易记录。"
            
            response = "最近的交易记录：\n"
            for trans in transactions:
                response += f"- {trans.timestamp.strftime('%Y-%m-%d %H:%M:%S')} | {trans.type} | {trans.amount:+.2f} 元 | {trans.description}\n"
            return response
        
        elif "转账" in message or (message.startswith("转") and any(char.isdigit() for char in message)):
            # 改进的转账解析逻辑
            # 支持多种格式：转账100元给user002、转账100给user002、转100元到user002等
            try:
                import re
                # 提取金额（支持整数和小数）
                amount_match = re.search(r'(\d+(?:\.\d+)?)', message)
                if not amount_match:
                    return "转账格式不正确，请提供转账金额。例如：转账100元给user002"
                
                amount = float(amount_match.group(1))
                
                # 提取目标账户（支持多种表达方式）
                # 匹配：给、到、转给、转至 后面的账户ID（支持"元给"或"到"）
                to_account_match = re.search(r'(?:元\s*)?(?:给|到|转给|转至)\s*(\w+)', message)
                if not to_account_match:
                    # 尝试匹配单独的"给"或"到"
                    to_account_match = re.search(r'(?:给|到)\s*(\w+)', message)
                if not to_account_match:
                    # 尝试另一种格式：转账后直接跟账户ID（如：转账100user002）
                    to_account_match = re.search(r'转账\s*\d+(?:\.\d+)?\s*元?\s*(\w+)', message)
                if not to_account_match:
                    return "转账格式不正确，请提供收款账户。例如：转账100元给user002 或 转账100元到user002"
                
                to_account = to_account_match.group(1).strip()
                
                if amount <= 0:
                    return "转账金额必须大于0"
                
                transfer_request = TransferRequest(
                    to_account=to_account,
                    amount=amount,
                    description="通过智能体转账"
                )
                result = self.bank_service.transfer(account_id, transfer_request)
                return result.get("message", "转账失败")
            except ValueError as e:
                return f"转账金额格式错误：{str(e)}"
            except Exception as e:
                return f"转账处理出错：{str(e)}。请使用格式：转账XX元给账户ID（例如：转账100元给user002）"
        
        elif "账户" in message or "信息" in message:
            context = self._get_account_context(account_id)
            return context
        
        else:
            # 默认回复
            return f"您好！我是银行智能助手。我可以帮您：\n1. 查询账户余额\n2. 查看交易记录\n3. 执行转账操作\n4. 查询账户信息\n\n您可以说：'我的余额是多少？' 或 '查看交易记录' 等。"
    
    async def process_with_ai(self, request: ChatRequest) -> str:
        """使用OpenAI API处理消息（如果配置了API Key）"""
        if not self.openai_api_key:
            # 如果没有配置API Key，使用简单规则处理
            return self.process_message(request)
        
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.openai_api_key)
            
            # 获取账户上下文
            account_context = self._get_account_context(request.account_id)
            
            # 构建提示词
            system_prompt = f"""你是一个银行智能助手。以下是用户的账户信息：

{account_context}

你可以帮助用户：
1. 查询账户余额
2. 查看交易记录
3. 执行转账操作（需要用户明确指定金额和收款账户）
4. 回答银行相关问题

请用友好、专业的语气回复用户。如果需要执行转账等操作，请明确告诉用户操作结果。
如果用户的问题需要执行实际操作，请用简洁的中文回复操作结果。"""

            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": request.message}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            ai_response = response.choices[0].message.content
            
            # 检查是否需要执行操作
            if "转账" in request.message.lower() or (request.message.lower().startswith("转") and any(char.isdigit() for char in request.message)):
                # 尝试解析并执行转账
                try:
                    import re
                    # 提取金额
                    amount_match = re.search(r'(\d+(?:\.\d+)?)', request.message)
                    # 提取目标账户（支持多种表达方式）
                    # 匹配：给、到、转给、转至 后面的账户ID（支持"元给"或"到"）
                    to_match = re.search(r'(?:元\s*)?(?:给|到|转给|转至)\s*(\w+)', request.message)
                    if not to_match:
                        # 尝试匹配单独的"给"或"到"
                        to_match = re.search(r'(?:给|到)\s*(\w+)', request.message)
                    if not to_match:
                        # 尝试另一种格式：转账后直接跟账户ID
                        to_match = re.search(r'转账\s*\d+(?:\.\d+)?\s*元?\s*(\w+)', request.message)
                    
                    if amount_match and to_match:
                        amount = float(amount_match.group(1))
                        to_account = to_match.group(1).strip()
                        
                        if amount > 0:
                            transfer_request = TransferRequest(
                                to_account=to_account,
                                amount=amount,
                                description="通过智能体转账"
                            )
                            result = self.bank_service.transfer(request.account_id, transfer_request)
                            if result.get("success"):
                                return result.get("message", ai_response)
                            else:
                                return f"转账失败：{result.get('message', '未知错误')}"
                except Exception as e:
                    # 如果解析失败，返回AI的回复
                    pass
            
            return ai_response
            
        except Exception as e:
            # 如果AI调用失败，回退到简单规则处理
            return self.process_message(request)

