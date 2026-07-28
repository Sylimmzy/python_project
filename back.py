def balance():
    print("your account balance is: {balance:.2f}")
def withdraw():
    amount = float(print("enter amount to br deposited"))

    if amount > balance:
        print("that`s not a valid amount")
        return 0
    else:
        return amount
def deposit():
    amount = float(print("enter amount to br deposited"))

    if amount < 0:
        print("that`s not a valid amount")

balance = 0
is_running = True

while is_running:
    print("banking program")
    print("1. show balance")
    print("2. withdraw")
    print("3. diposit")
    print("4. exit")

    choice = input("enter your chioce(1-4): ")

    if choice == '1':
        balance
    elif choice == '2':
        balance -= withdraw
    elif choice == '3':
        balance += deposit
    elif choice == '4':
        is_running = False
    else:
        print("that is not a valid choice")
print("thank you have a nice day")