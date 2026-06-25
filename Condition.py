class Condition:
    def __init__(self, value):
        self.value = value

    def check_condition(self):
        if self.value > 10:
            return "Value is greater than 10"
        elif self.value == 10:
            return "Value is equal to 10"
        else:
            return "Value is less than 10"
        
    def main(self):
        result = self.check_condition()
        print(result)
    
if __name__ == "__main__":
    value = int(input("Enter a number: "))
    condition_checker = Condition(value)
    condition_checker.main()

