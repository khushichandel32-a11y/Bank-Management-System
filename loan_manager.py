import logging
from decimal import Decimal

logger = logging.getLogger(__name__)

class LoanManager:
    def __init__(self, db_manager, account_manager):
        self.db = db_manager
        self.account_mgr = account_manager
    
    def apply_loan(self, account_number, loan_amount, interest_rate, loan_term_months):
        try:
            loan_amount = float(loan_amount)
            loan_amount = Decimal(str(loan_amount))
            interest_rate = float(interest_rate)
            interest_rate = Decimal(str(interest_rate))
            loan_term_months = int(loan_term_months)
            if loan_amount <= 0:
                logger.error("Loan amount must be greater than 0")
                return False
            if interest_rate < 0 or loan_term_months <= 0:
                logger.error("Invalid interest rate or loan term")
                return False
            if not self.account_mgr.account_exists(account_number):
                logger.error(f"Account not found")
                return False
            monthly_payment = self.calculate_emi(float(loan_amount), float(interest_rate), loan_term_months)
            query = "INSERT INTO loans (account_number, loan_amount, interest_rate, loan_term_months, monthly_payment, loan_status) VALUES (%s, %s, %s, %s, %s, %s)"
            values = (account_number, float(loan_amount), float(interest_rate), loan_term_months, monthly_payment, 'Active')
            if self.db.execute_update(query, values):
                logger.info(f"Loan approved: {loan_amount}")
                return True
            return False
        except Exception as err:
            logger.error(f"Loan application error: {err}")
            return False
    
    def calculate_emi(self, principal, annual_rate, months):
        if annual_rate == 0:
            return principal / months
        monthly_rate = annual_rate / (12 * 100)
        emi = (principal * monthly_rate * (1 + monthly_rate) ** months) / ((1 + monthly_rate) ** months - 1)
        return round(emi, 2)
    
    def pay_loan(self, account_number, payment_amount):
        try:
            payment_amount = float(payment_amount)
            payment_amount = Decimal(str(payment_amount))
            if payment_amount <= 0:
                logger.error("Payment amount must be greater than 0")
                return False
            query = "SELECT loan_id, amount_paid, monthly_payment FROM loans WHERE account_number = %s AND loan_status = 'Active'"
            result = self.db.get_one_result(query, (account_number,))
            if not result:
                logger.error(f"No active loan found")
                return False
            loan_id, amount_paid, monthly_payment = result
            amount_paid = float(amount_paid)
            amount_paid = Decimal(str(amount_paid))
            monthly_payment = float(monthly_payment)
            monthly_payment = Decimal(str(monthly_payment))
            new_amount_paid = amount_paid + payment_amount
            update_query = "UPDATE loans SET amount_paid = %s WHERE loan_id = %s"
            if not self.db.execute_update(update_query, (float(new_amount_paid), loan_id)):
                return False
            trans_query = "INSERT INTO transactions (account_number, transaction_type, amount, description) VALUES (%s, %s, %s, %s)"
            if self.db.execute_update(trans_query, (account_number, 'Loan Payment', float(payment_amount), f"Loan payment of {payment_amount}")):
                logger.info(f"Loan payment: {payment_amount}")
                return True
            return False
        except Exception as err:
            logger.error(f"Loan payment error: {err}")
            return False
    
    def get_loan_details(self, account_number):
        query = "SELECT loan_id, account_number, loan_amount, interest_rate, loan_term_months, monthly_payment, amount_paid, loan_status, date_created FROM loans WHERE account_number = %s AND loan_status = 'Active'"
        return self.db.get_one_result(query, (account_number,))
    
    def get_all_loans(self):
        query = "SELECT loan_id, account_number, loan_amount, interest_rate, monthly_payment, amount_paid, loan_status FROM loans WHERE loan_status = 'Active'"
        return self.db.execute_query(query)
    
    def close_loan(self, account_number):
        query = "UPDATE loans SET loan_status = 'Completed' WHERE account_number = %s AND loan_status = 'Active'"
        return self.db.execute_update(query, (account_number,))