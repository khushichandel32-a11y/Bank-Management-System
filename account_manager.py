import string
import random
from datetime import datetime
from db_manager import DatabaseManager
import logging
import hashlib

logger = logging.getLogger(__name__)

class AccountManager:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def generate_account_number(self):
        characters = string.ascii_uppercase + string.digits
        account_number = ''.join(random.choices(characters, k=12))
        while self.account_exists(account_number):
            account_number = ''.join(random.choices(characters, k=12))
        return account_number
    
    def account_exists(self, account_number):
        query = "SELECT account_number FROM accounts WHERE account_number = %s"
        result = self.db.get_one_result(query, (account_number,))
        return result is not None
    
    def create_account(self, name, email, phone, account_type, initial_deposit, password):
        try:
            account_number = self.generate_account_number()
            password_hash = self.hash_password(password) if password else ""
            query = "INSERT INTO accounts (account_number, account_holder_name, email, phone_number, account_type, balance, password_hash, account_status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
            values = (account_number, name, email, phone, account_type, initial_deposit, password_hash, 'Active')
            if self.db.execute_update(query, values):
                logger.info(f"Account created: {account_number}")
                return account_number
            return None
        except Exception as err:
            logger.error(f"Account creation error: {err}")
            return None
    
    def get_account_details(self, account_number):
        query = "SELECT account_id, account_number, account_holder_name, email, phone_number, account_type, balance, account_status, date_created FROM accounts WHERE account_number = %s"
        return self.db.get_one_result(query, (account_number,))
    
    def get_all_accounts(self):
        query = "SELECT account_number, account_holder_name, account_type, balance, account_status FROM accounts WHERE account_status = 'Active' ORDER BY date_created DESC"
        return self.db.execute_query(query)
    
    def update_account_status(self, account_number, status):
        if status not in ['Active', 'Inactive', 'Blocked']:
            logger.error("Invalid status")
            return False
        query = "UPDATE accounts SET account_status = %s WHERE account_number = %s"
        return self.db.execute_update(query, (status, account_number))
    
    def get_balance(self, account_number):
        query = "SELECT balance FROM accounts WHERE account_number = %s"
        result = self.db.get_one_result(query, (account_number,))
        return result[0] if result else None
    
    def update_balance(self, account_number, amount):
        query = "UPDATE accounts SET balance = %s WHERE account_number = %s"
        return self.db.execute_update(query, (amount, account_number))
    
    def verify_password(self, account_number, password):
        query = "SELECT password_hash FROM accounts WHERE account_number = %s"
        result = self.db.get_one_result(query, (account_number,))
        if result:
            stored_hash = result[0]
            provided_hash = self.hash_password(password)
            if stored_hash == provided_hash:
                logger.info(f"Password verified for account {account_number}")
                return True
            else:
                logger.error(f"Password mismatch for account {account_number}")
                return False
        logger.error(f"Account {account_number} not found")
        return False
    
    def delete_account(self, account_number):
        query = "DELETE FROM accounts WHERE account_number = %s"
        return self.db.execute_update(query, (account_number,))