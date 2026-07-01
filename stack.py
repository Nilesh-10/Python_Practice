class stack:
    def __init__(self):
        self.items = []
    
    def is_empty(self):
        return len(self.items) == 0
    
    def pop(self):
        if not self.is_empty():
            return self.items.pop()
        else:
            return "Stack's empty"
    
    def push(self, num):
        self.items.append(num)
    
    def peek(self):
        if not self.is_empty():
            return self.items[-1]
        else:
            return "Stack's empty"
            
if __name__ == "__main__":
    s = stack()
    s.push(10)
    print(s.peek())
    s.push(20)
    s.push(12)
    print(s.peek())
    s.pop()
    print(s.peek())
    
    
    
    