ls = list(input("Enter the list of numbers separated by space: ").split())
ls = [int(i) for i in ls]
largest = second_largest = ls[0]

for num in ls:
    if num > largest:
        second_largest = largest
        largest = num
    elif num > second_largest and num != largest:
        second_largest = num

print(f"The largest is {largest} and the second largest is {second_largest}")

