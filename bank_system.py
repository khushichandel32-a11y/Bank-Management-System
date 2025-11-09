
import os
import sys
from db_manager import DatabaseManager
from account_manager import AccountManager
from transaction_manager import TransactionManager
from loan_manager import LoanManager
import logging


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bank_system.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class BankManagementSystem:
    """Main Bank Management System with 12+ Features"""
    
    def __init__(self):
        """Initialize the bank system"""
        self.db = DatabaseManager()
        if not self.db.connect():
            logger.error("Failed to connect to database. Exiting.")
            sys.exit(1)
        
        self.account_mgr = AccountManager(self.db)
        self.transaction_mgr = TransactionManager(self.db, self.account_mgr)
        self.loan_mgr = LoanManager(self.db, self.account_mgr)
        self.current_account = None
        logger.info("✓ Bank Management System Initialized")
    
    def display_main_menu(self):
        """Display main menu"""
        print("\n" + "="*60)
        print("        BANK MANAGEMENT SYSTEM".center(60))
        print("="*60)
        print("\n1. Create New Account")
        print("2. Login to Account")
        print("3. View All Accounts")
        print("4. Exit\n")
    
    def display_account_menu(self):
        """Display account menu"""
        print("\n" + "-"*60)
        print(f"Logged in as: {self.current_account}".center(60))
        print("-"*60)
        print("\n--- TRANSACTION FEATURES ---")
        print("1. Check Balance")
        print("2. Deposit Money")
        print("3. Withdraw Money")
        print("4. Transfer Money to Another Account")
        print("5. View Transaction History")
        
        print("\n--- ACCOUNT FEATURES ---")
        print("6. View Account Details")
        print("7. Update Account Status")
        
        print("\n--- LOAN FEATURES ---")
        print("8. Apply for Loan")
        print("9. Pay Loan Installment")
        print("10. View Loan Details")
        print("11. View All Loans (Admin)")
        
        print("\n--- SYSTEM FEATURES ---")
        print("12. Generate Account Report")
        print("13. Logout\n")
    
    def create_account_menu(self):
        """Feature 1: Create New Account with auto-generated account number"""
        print("\n--- CREATE NEW ACCOUNT ---")
        try:
            name = input("Enter Account Holder Name: ").strip()
            if not name:
                print("✗ Name cannot be empty")
                return
            
            email = input("Enter Email: ").strip()
            phone = input("Enter Phone Number: ").strip()
            
            print("\nAccount Types: 1. Savings  2. Checking  3. Business")
            account_type_choice = input("Select Account Type (1-3): ").strip()
            account_types = {'1': 'Savings', '2': 'Checking', '3': 'Business'}
            account_type = account_types.get(account_type_choice, 'Savings')
            
            initial_deposit = float(input("Initial Deposit Amount: ") or "0")
            if initial_deposit < 0:
                print("✗ Amount cannot be negative")
                return
            
            password = input("Set Password: ").strip()
            if len(password) < 4:
                print("✗ Password must be at least 4 characters")
                return
            
            account_number = self.account_mgr.create_account(name, email, phone, account_type, initial_deposit, password)
            
            if account_number:
                print(f"\n✓ SUCCESS! Your Account Number: {account_number}")
                print(f"  Account Type: {account_type}")
                print(f"  Initial Balance: Rs. {initial_deposit:.2f}")
            else:
                print("✗ Failed to create account")
        except ValueError:
            print("✗ Invalid input. Please enter valid values.")
        except Exception as err:
            print(f"✗ Error: {err}")
    
    def login_account_menu(self):
        """Feature 2: Login to Account"""
        print("\n--- LOGIN TO ACCOUNT ---")
        account_number = input("Enter Account Number: ").strip().upper()
        
        if not self.account_mgr.account_exists(account_number):
            print("✗ Account not found")
            return
        
        password = input("Enter Password: ").strip()
        
        if self.account_mgr.verify_password(account_number, password):
            self.current_account = account_number
            print(f"✓ Successfully logged in!")
            self.account_operations_menu()
        else:
            print("✗ Invalid password")
    
    def account_operations_menu(self):
        """Feature 3-13: Account operations menu"""
        while self.current_account:
            self.display_account_menu()
            choice = input("Enter your choice (1-13): ").strip()
            
            if choice == '1':
                self.check_balance()
            elif choice == '2':
                self.deposit_money()
            elif choice == '3':
                self.withdraw_money()
            elif choice == '4':
                self.transfer_money()
            elif choice == '5':
                self.view_transaction_history()
            elif choice == '6':
                self.view_account_details()
            elif choice == '7':
                self.update_account_status()
            elif choice == '8':
                self.apply_loan()
            elif choice == '9':
                self.pay_loan()
            elif choice == '10':
                self.view_loan_details()
            elif choice == '11':
                self.view_all_loans()
            elif choice == '12':
                self.generate_account_report()
            elif choice == '13':
                self.logout()
            else:
                print("✗ Invalid choice. Please try again.")
    
    def check_balance(self):
        """Feature 1: Check Account Balance"""
        balance = self.account_mgr.get_balance(self.current_account)
        if balance is not None:
            print(f"\n✓ Current Balance: Rs. {balance:.2f}")
        else:
            print("✗ Error retrieving balance")
    
    def deposit_money(self):
        """Feature 2: Deposit Money"""
        try:
            amount = float(input("\nEnter Deposit Amount: "))
            if amount <= 0:
                print("✗ Amount must be greater than 0")
                return
            
            description = input("Description (optional): ").strip() or "Deposit"
            
            if self.transaction_mgr.deposit(self.current_account, amount, description):
                print("✓ Deposit successful!")
            else:
                print("✗ Deposit failed")
        except ValueError:
            print("✗ Invalid amount")
    
    def withdraw_money(self):
        """Feature 3: Withdraw Money"""
        try:
            amount = float(input("\nEnter Withdrawal Amount: "))
            if amount <= 0:
                print("✗ Amount must be greater than 0")
                return
            
            description = input("Description (optional): ").strip() or "Withdrawal"
            
            if self.transaction_mgr.withdraw(self.current_account, amount, description):
                print("✓ Withdrawal successful!")
            else:
                print("✗ Withdrawal failed")
        except ValueError:
            print("✗ Invalid amount")
    
    def transfer_money(self):
        """Feature 4: Transfer Money"""
        try:
            to_account = input("\nEnter Recipient Account Number: ").strip().upper()
            if not self.account_mgr.account_exists(to_account):
                print("✗ Recipient account not found")
                return
            
            amount = float(input("Enter Transfer Amount: "))
            if amount <= 0:
                print("✗ Amount must be greater than 0")
                return
            
            description = input("Description (optional): ").strip() or "Transfer"
            
            if self.transaction_mgr.transfer(self.current_account, to_account, amount, description):
                print("✓ Transfer successful!")
            else:
                print("✗ Transfer failed")
        except ValueError:
            print("✗ Invalid input")
    
    def view_transaction_history(self):
        """Feature 5: View Transaction History"""
        try:
            limit = input("\nHow many transactions to view? (default 10): ").strip() or "10"
            limit = int(limit)
            
            transactions = self.transaction_mgr.get_transaction_history(self.current_account, limit)
            
            if transactions:
                print(f"\n--- LAST {limit} TRANSACTIONS ---")
                print(f"{'ID':<5} {'Type':<12} {'Amount':<10} {'Date':<20} {'Description':<20}")
                print("-" * 70)
                for trans in transactions:
                    trans_id, trans_type, amount, date, desc, _, _ = trans
                    print(f"{trans_id:<5} {trans_type:<12} Rs.{amount:<8.2f} {str(date):<20} {desc:<20}")
            else:
                print("✗ No transactions found")
        except ValueError:
            print("✗ Invalid input")
    
    def view_account_details(self):
        """Feature 6: View Account Details"""
        details = self.account_mgr.get_account_details(self.current_account)
        if details:
            account_id, acc_num, name, email, phone, acc_type, balance, status, date = details
            print(f"\n--- ACCOUNT DETAILS ---")
            print(f"Account ID: {account_id}")
            print(f"Account Number: {acc_num}")
            print(f"Account Holder: {name}")
            print(f"Email: {email}")
            print(f"Phone: {phone}")
            print(f"Account Type: {acc_type}")
            print(f"Balance: Rs. {balance:.2f}")
            print(f"Status: {status}")
            print(f"Created: {date}")
        else:
            print("✗ Error retrieving account details")
    
    def update_account_status(self):
        """Feature 7: Update Account Status"""
        print("\nAccount Status Options:")
        print("1. Active")
        print("2. Inactive")
        print("3. Blocked")
        
        choice = input("Select new status (1-3): ").strip()
        status_map = {'1': 'Active', '2': 'Inactive', '3': 'Blocked'}
        status = status_map.get(choice)
        
        if status and self.account_mgr.update_account_status(self.current_account, status):
            print(f"✓ Account status updated to {status}")
        else:
            print("✗ Failed to update status")
    
    def apply_loan(self):
        """Feature 8: Apply for Loan"""
        try:
            print("\n--- LOAN APPLICATION ---")
            loan_amount = float(input("Enter Loan Amount: "))
            interest_rate = float(input("Enter Annual Interest Rate (%): "))
            loan_term = int(input("Enter Loan Term (months): "))
            
            if self.loan_mgr.apply_loan(self.current_account, loan_amount, interest_rate, loan_term):
                print("✓ Loan application successful!")
            else:
                print("✗ Loan application failed")
        except ValueError:
            print("✗ Invalid input")
    
    def pay_loan(self):
        """Feature 9: Pay Loan Installment"""
        try:
            amount = float(input("\nEnter Payment Amount: "))
            if amount <= 0:
                print("✗ Amount must be greater than 0")
                return
            
            if self.loan_mgr.pay_loan(self.current_account, amount):
                print("✓ Loan payment successful!")
            else:
                print("✗ Loan payment failed")
        except ValueError:
            print("✗ Invalid amount")
    
    def view_loan_details(self):
        """Feature 10: View Loan Details"""
        loan = self.loan_mgr.get_loan_details(self.current_account)
        if loan:
            loan_id, acc_num, amount, rate, term, monthly_pay, amount_paid, status, date = loan
            print(f"\n--- LOAN DETAILS ---")
            print(f"Loan ID: {loan_id}")
            print(f"Loan Amount: Rs. {amount:.2f}")
            print(f"Interest Rate: {rate}% p.a.")
            print(f"Loan Term: {term} months")
            print(f"Monthly Payment: Rs. {monthly_pay:.2f}")
            print(f"Amount Paid: Rs. {amount_paid:.2f}")
            print(f"Status: {status}")
            print(f"Applied Date: {date}")
        else:
            print("✗ No active loan found")
    
    def view_all_loans(self):
        """Feature 11: View All Loans (Admin)"""
        loans = self.loan_mgr.get_all_loans()
        if loans:
            print(f"\n--- ALL ACTIVE LOANS ---")
            print(f"{'Loan ID':<8} {'Account':<15} {'Amount':<12} {'Rate':<6} {'Monthly Pay':<12} {'Paid':<12}")
            print("-" * 75)
            for loan in loans:
                loan_id, acc_num, amount, rate, monthly_pay, amount_paid, status = loan
                print(f"{loan_id:<8} {acc_num:<15} Rs.{amount:<10.2f} {rate:<6.2f}% Rs.{monthly_pay:<10.2f} Rs.{amount_paid:<10.2f}")
        else:
            print("✗ No loans found")
    
    def generate_account_report(self):
        """Feature 12: Generate Account Report"""
        print("\n--- GENERATING ACCOUNT REPORT ---")
        details = self.account_mgr.get_account_details(self.current_account)
        transactions = self.transaction_mgr.get_transaction_history(self.current_account, 20)
        loan = self.loan_mgr.get_loan_details(self.current_account)
        
        report = f"""
BANK ACCOUNT REPORT
{'='*60}
Generated: {__import__('datetime').datetime.now()}

ACCOUNT INFORMATION:
{'-'*60}
Account Number: {details[1]}
Account Holder: {details[2]}
Email: {details[3]}
Phone: {details[4]}
Account Type: {details[5]}
Current Balance: Rs. {details[6]:.2f}
Status: {details[7]}
Created: {details[8]}

RECENT TRANSACTIONS (Last 20):
{'-'*60}
"""
        if transactions:
            for trans in transactions:
                trans_id, trans_type, amount, date, desc, _, _ = trans
                report += f"{trans_type:<12} Rs. {amount:<10.2f} {date} - {desc}\n"
        else:
            report += "No transactions found\n"
        
        report += f"\n{'='*60}\n"
        
        if loan:
            report += f"\nLOAN INFORMATION:\n{'-'*60}\n"
            loan_id, _, amount, rate, term, monthly_pay, amount_paid, status, date = loan
            report += f"Loan Amount: Rs. {amount:.2f}\n"
            report += f"Interest Rate: {rate}%\n"
            report += f"Monthly Payment: Rs. {monthly_pay:.2f}\n"
            report += f"Amount Paid: Rs. {amount_paid:.2f}\n"
            report += f"Status: {status}\n"
        
        print(report)
        
        # Save report to file
        try:
            filename = f"report_{self.current_account}_{__import__('datetime').datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(filename, 'w') as f:
                f.write(report)
            print(f"\n✓ Report saved as: {filename}")
        except Exception as err:
            print(f"✗ Could not save report: {err}")
    
    def view_all_accounts(self):
        """Display all accounts in the system"""
        accounts = self.account_mgr.get_all_accounts()
        if accounts:
            print(f"\n--- ALL ACCOUNTS ---")
            print(f"{'Account Number':<15} {'Account Holder':<20} {'Type':<12} {'Balance':<12} {'Status':<10}")
            print("-" * 75)
            for account in accounts:
                acc_num, holder, acc_type, balance, status = account
                print(f"{acc_num:<15} {holder:<20} {acc_type:<12} Rs.{balance:<10.2f} {status:<10}")
        else:
            print("✗ No accounts found")
    
    def logout(self):
        """Logout from current account"""
        self.current_account = None
        print("\n✓ Logged out successfully")
    
    def run(self):
        """Main application loop"""
        while True:
            self.display_main_menu()
            choice = input("Enter your choice (1-4): ").strip()
            
            if choice == '1':
                self.create_account_menu()
            elif choice == '2':
                self.login_account_menu()
            elif choice == '3':
                self.view_all_accounts()
            elif choice == '4':
                print("\n✓ Thank you for using Bank Management System. Goodbye!")
                self.db.disconnect()
                break
            else:
                print("✗ Invalid choice. Please try again.")

def main():
    """Entry point of the application"""
    try:
        bank_system = BankManagementSystem()
        bank_system.run()
    except KeyboardInterrupt:
        print("\n\n✗ Application interrupted by user")
    except Exception as err:
        logger.error(f"✗ Fatal error: {err}")
        print(f"✗ An error occurred: {err}")

if __name__ == "__main__":
    main()
