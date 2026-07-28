def main(num):
    binary_value = []

    while num >  0:
        binary_value.insert(0, str(num % 2))
        num //= 2

    print(f"Here's the binary value: {''.join(binary_value)}")

if __name__ == "__main__":
    while True:
        number = input("Enter the decinal number or 'q' to quit: ")
        if number.isdigit():
            main(int(number))
        else:
            break