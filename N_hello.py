class Hello:
    def __init__(self, value):
        self.n = value

    def n_hello(self) -> None: 
        if self.n > 200:
            print("Number entered more than expected value")
            return
        for i in range(self.n):
            print(f"{i+1} Hello")

if __name__ == "__main__":
    n = int(input("Enter the number less that 200: "))
    hello = Hello(n)
    hello.n_hello()
