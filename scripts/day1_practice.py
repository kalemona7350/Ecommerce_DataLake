# Task 1
amount = "ABC"

try:
    amount = float(amount)
    print(amount)

except ValueError:
    print("Invalid amount")


