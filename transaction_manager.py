from datetime import datetime
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)

class TransactionManager:
    def __init__(self, db_manager, account_manager):
        self.db = db_manager
        self.account_mgr = account_manager
    
    def deposit(self, account_number, amount, description="Deposit"):
        try:
            amount = Decimal(str(amount))
            if amount <= 0:
                logger.error("Amount must be greater than 0")
                return False
            current_balance = self.account_mgr.get_balance(account_number)
            if current_balance is None:
                logger.error(f"Account {account_number} not found")
                return False
            current_balance = Decimal(str(current_balance))
            new_balance = current_balance + amount
            if not self.account_mgr.update_balance(account_number, new_balance):
                return False
            query = "INSERT INTO transactions (account_number, transaction_type, amount, description, balance_after) VALUES (%s, %s, %s, %s, %s)"
            values = (account_number, 'Deposit', float(amount), description, float(new_balance))
            if self.db.execute_update(query, values):
                logger.info(f"Deposit successful: {amount}")
                return True
            return False
        except Exception as err:
            logger.error(f"Deposit error: {err}")
            return False
    
    def withdraw(self, account_number, amount, description="Withdrawal"):
        try:
            amount = Decimal(str(amount))
            if amount <= 0:
                logger.error("Amount must be greater than 0")
                return False
            current_balance = self.account_mgr.get_balance(account_number)
            if current_balance is None:
                logger.error(f"Account {account_number} not found")
                return False
            current_balance = Decimal(str(current_balance))
            if amount > current_balance:
                logger.error(f"Insufficient balance. Current: {current_balance}, Requested: {amount}")
                return False
            new_balance = current_balance - amount
            if not self.account_mgr.update_balance(account_number, new_balance):
                return False
            query = "INSERT INTO transactions (account_number, transaction_type, amount, description, balance_after) VALUES (%s, %s, %s, %s, %s)"
            values = (account_number, 'Withdrawal', float(amount), description, float(new_balance))
            if self.db.execute_update(query, values):
                logger.info(f"Withdrawal successful: {amount}")
                return True
            return False
        except Exception as err:
            logger.error(f"Withdrawal error: {err}")
            return False
    
    def transfer(self, from_account, to_account, amount, description="Transfer"):
        try:
            amount = Decimal(str(amount))
            if amount <= 0:
                logger.error("Amount must be greater than 0")
                return False
            if from_account == to_account:
                logger.error("Cannot transfer to same account")
                return False
            from_balance = self.account_mgr.get_balance(from_account)
            to_balance = self.account_mgr.get_balance(to_account)
            if from_balance is None or to_balance is None:
                logger.error("Account not found")
                return False
            from_balance = Decimal(str(from_balance))
            to_balance = Decimal(str(to_balance))
            if amount > from_balance:
                logger.error("Insufficient balance")
                return False
            new_from_balance = from_balance - amount
            new_to_balance = to_balance + amount
            if not self.account_mgr.update_balance(from_account, new_from_balance):
                return False
            if not self.account_mgr.update_balance(to_account, new_to_balance):
                return False
            query = "INSERT INTO transactions (account_number, transaction_type, amount, description, recipient_account, balance_after) VALUES (%s, %s, %s, %s, %s, %s)"
            if not self.db.execute_update(query, (from_account, 'Transfer', float(amount), f"Transfer to {to_account}", to_account, float(new_from_balance))):
                return False
            if not self.db.execute_update(query, (to_account, 'Transfer', float(amount), f"Transfer from {from_account}", from_account, float(new_to_balance))):
                return False
            logger.info(f"Transfer successful: {amount}")
            return True
        except Exception as err:
            logger.error(f"Transfer error: {err}")
            return False
    
    def get_transaction_history(self, account_number, limit=10):
        query = "SELECT transaction_id, transaction_type, amount, transaction_date, description, recipient_account, balance_after FROM transactions WHERE account_number = %s ORDER BY transaction_date DESC LIMIT %s"
        return self.db.execute_query(query, (account_number, limit))
    
    def get_all_transactions(self):
        query = "SELECT transaction_id, account_number, transaction_type, amount, transaction_date, description FROM transactions ORDER BY transaction_date DESC"
        return self.db.execute_query(query)