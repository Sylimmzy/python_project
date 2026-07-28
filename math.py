import random

def spin_row():
    symbols = ['🍇', '🍈', '🍉', '🍎', '🍍']
    return [random.choice(symbols) for symbol in range(3)]

def print_row(row):
    print(" | ".join(row))
    
def pay_out(row, bet):
    if row[0] == row[1] == row[2]:
        if row[0] == '🍇':
            return bet * 3
        elif row[0] == "🍈":
            return bet * 4
        elif row[0] == "🍉":
            return bet * 6
        elif row[0] == "🍎":
            return bet * 7
        elif row[0] == "🍍":
            return bet * 8

    return 0
        
def main():
    balance = 100
    print("***********************")=.
    print("welcome to python slot")
    print("symbols:🍇 🍈 🍉 🍎 🍍 ")
    print("***********************")

    while balance > 0:
        print(f"curent balancei is: ${balance}")

        bet = input("place your bet amount: ")

        if not bet.isdigit():
            print("please enter a valid number")
            continue
        bet = int(bet)
        if bet > balance:
            print("insufficient funds")
            continue
        if bet <= 0:
            print("bet must be greater than 0")
            continue

        balance -= bet

        row = spin_row()
        print("spinning.....\n")
        print(row)

        payout = pay_out(row, bet)

        if payout > 0:
            print(f"you wwon ${pay_out}")
        else:
            print("sorry you lost this round")
        balance += payout


if __name__ == '__main__':
    main()
