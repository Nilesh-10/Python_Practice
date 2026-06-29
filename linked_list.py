class node:
    def __init__(self,data):
        self.data=data
        self.next = None
    
    def get_data(self,root):
        if not root:
            return
        res = []
        while root:
            res.append(root.data)
            root = root.next
        return res

    def add_data(self,root,data):
        if not root:
            return
        while root.next:
            root = root.next
        root.next = node(data)

    def delete_data(self,root,data):
        if not root:
            return
        if root.data == data:
            return root.next
        current = root
        while current.next:
            if current.next.data == data:
                current.next = current.next.next
                return root
            current = current.next
        return root

if __name__ == "__main__":
    root = node(1)
    root.add_data(root,2)
    root.add_data(root,3)
    print(root.get_data(root))
    root = root.delete_data(root,2)
    print("After deletion:", root.get_data(root))