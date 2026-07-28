"""
Simple Banking System
======================
A console-based banking system built with Python.

Features:
- Create accounts (Savings / Current)
- Deposit, Withdraw, Transfer funds
- View balance and transaction history
- Data persists between runs (stored in accounts_data.json)
- Basic PIN authentication per account

Run it with:  python banking_system.py
"""

import json
import os
import random
from datetime import datetime

DATA_FILE = "accounts_data.json"


class InsufficientFundsError(Exception):
    pass


class AccountNotFoundError(Exception):
    pass


class Account:
    def __init__(self, acc_number, name, pin, acc_type="Savings", balance=0.0, history=None):
        self.acc_number = acc_number
        self.name = name
        self.pin = pin
        self.acc_type = acc_type
        self.balance = balance
        self.history = history if history is not None else []

    def _log(self, description, amount):
        self.history.append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "description": description,
            "amount": round(amount, 2),
            "balance_after": round(self.balance, 2),
        })

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self.balance += amount
        self._log("Deposit", amount)

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        if amount > self.balance:
            raise InsufficientFundsError("Insufficient funds for this withdrawal.")
        self.balance -= amount
        self._log("Withdrawal", -amount)

    def to_dict(self):
        return {
            "acc_number": self.acc_number,
            "name": self.name,
            "pin": self.pin,
            "acc_type": self.acc_type,
            "balance": self.balance,
            "history": self.history,
        }

    @staticmethod
    def from_dict(d):
        return Account(
            d["acc_number"], d["name"], d["pin"],
            d.get("acc_type", "Savings"), d.get("balance", 0.0), d.get("history", [])
        )


class Bank:
    def __init__(self, data_file=DATA_FILE):
        self.data_file = data_file
        self.accounts = {}
        self.load()

    # ---------- persistence ----------
    def load(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, "r") as f:
                raw = json.load(f)
            for acc_dict in raw.values():
                acc = Account.from_dict(acc_dict)
                self.accounts[acc.acc_number] = acc

    def save(self):
        raw = {acc_num: acc.to_dict() for acc_num, acc in self.accounts.items()}
        with open(self.data_file, "w") as f:
            json.dump(raw, f, indent=2)

    # ---------- account management ----------
    def generate_account_number(self):
        while True:
            number = str(random.randint(10**9, 10**10 - 1))  # 10-digit number
            if number not in self.accounts:
                return number

    def create_account(self, name, pin, acc_type="Savings", opening_deposit=0.0):
        acc_number = self.generate_account_number()
        account = Account(acc_number, name, pin, acc_type, opening_deposit)
        if opening_deposit > 0:
            account._log("Opening Deposit", opening_deposit)
        self.accounts[acc_number] = account
        self.save()
        return account

    def authenticate(self, acc_number, pin):
        account = self.accounts.get(acc_number)
        if not account:
            raise AccountNotFoundError("No account found with that number.")
        if account.pin != pin:
            raise PermissionError("Incorrect PIN.")
        return account

    def transfer(self, from_acc, to_acc_number, amount):
        if to_acc_number not in self.accounts:
            raise AccountNotFoundError("Recipient account does not exist.")
        to_acc = self.accounts[to_acc_number]
        from_acc.withdraw(amount)
        to_acc.deposit(amount)
        # overwrite the generic logs with more descriptive ones
        from_acc.history[-1]["description"] = f"Transfer to {to_acc_number}"
        to_acc.history[-1]["description"] = f"Transfer from {from_acc.acc_number}"
        self.save()


# ------------------------------------------------------------------
# Console interface
# ------------------------------------------------------------------

def pause():
    input("\nPress Enter to continue...")


def create_account_flow(bank):
    print("\n--- Create New Account ---")
    name = input("Full name: ").strip()
    pin = input("Set a 4-digit PIN: ").strip()
    while not (pin.isdigit() and len(pin) == 4):
        pin = input("PIN must be exactly 4 digits. Try again: ").strip()

    print("Account type: 1) Savings  2) Current")
    choice = input("Choose (1/2): ").strip()
    acc_type = "Current" if choice == "2" else "Savings"

    deposit_str = input("Opening deposit (0 if none): ").strip()
    try:
        opening_deposit = float(deposit_str) if deposit_str else 0.0
    except ValueError:
        opening_deposit = 0.0

    account = bank.create_account(name, pin, acc_type, opening_deposit)
    print(f"\nAccount created successfully!")
    print(f"Account Number: {account.acc_number}")
    print(f"Name: {account.name}  |  Type: {account.acc_type}")
    print(f"Balance: {account.balance:.2f}")
    pause()


def login_flow(bank):
    print("\n--- Login ---")
    acc_number = input("Account number: ").strip()
    pin = input("PIN: ").strip()
    try:
        account = bank.authenticate(acc_number, pin)
        account_menu(bank, account)
    except (AccountNotFoundError, PermissionError) as e:
        print(f"Login failed: {e}")
        pause()


def account_menu(bank, account):
    while True:
        print(f"\n=== Welcome, {account.name} (Acc: {account.acc_number}) ===")
        print("1. Check Balance")
        print("2. Deposit")
        print("3. Withdraw")
        print("4. Transfer")
        print("5. Transaction History")
        print("6. Logout")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            print(f"\nCurrent Balance: {account.balance:.2f}")
            pause()

        elif choice == "2":
            try:
                amount = float(input("Amount to deposit: ").strip())
                account.deposit(amount)
                bank.save()
                print(f"Deposited {amount:.2f}. New balance: {account.balance:.2f}")
            except ValueError as e:
                print(f"Error: {e}")
            pause()

        elif choice == "3":
            try:
                amount = float(input("Amount to withdraw: ").strip())
                account.withdraw(amount)
                bank.save()
                print(f"Withdrew {amount:.2f}. New balance: {account.balance:.2f}")
            except (ValueError, InsufficientFundsError) as e:
                print(f"Error: {e}")
            pause()

        elif choice == "4":
            to_acc = input("Recipient account number: ").strip()
            try:
                amount = float(input("Amount to transfer: ").strip())
                bank.transfer(account, to_acc, amount)
                print(f"Transferred {amount:.2f} to {to_acc}. New balance: {account.balance:.2f}")
            except (ValueError, InsufficientFundsError, AccountNotFoundError) as e:
                print(f"Error: {e}")
            pause()

        elif choice == "5":
            print("\n--- Transaction History ---")
            if not account.history:
                print("No transactions yet.")
            else:
                for tx in account.history:
                    print(f"{tx['timestamp']}  |  {tx['description']:<25}  |  "
                          f"Amount: {tx['amount']:>10.2f}  |  Balance After: {tx['balance_after']:.2f}")
            pause()

        elif choice == "6":
            print("Logged out.")
            break
        else:
            print("Invalid option, try again.")


def main():
    bank = Bank()
    while True:
        print("\n======================================")
        print("        PYTHON BANKING SYSTEM")
        print("======================================")
        print("1. Create Account")
        print("2. Login")
        print("3. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            create_account_flow(bank)
        elif choice == "2":
            login_flow(bank)
        elif choice == "3":
            print("Thank you for banking with us. Goodbye!")
            break
        else:
            print("Invalid option, try again.")


if __name__ == "__main__":
    main()