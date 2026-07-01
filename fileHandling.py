import os 
from pathlib import Path

def read_file_folder():
    path = Path('')
    ls = list(path.rglob('*'))
    for i,f in enumerate(ls):
        print(f"{i+1}. {f}")


def create_file():
    try:
        read_file_folder()
        name = input("Enter the name of the file to create: ")
        path = Path(name)
        if not path.exists():
            with open(path, 'w') as f:
                info = input("Enter the content of the file: ")
                f.write(info)
        
        else:
            print("File already exists.")

    except Exception as e:
        print("An error occured while creating the file:",e)

def update_file():
    try:
        read_file_folder()
        name = input("Enter the name of the file to update: ")
        path = Path(name)
        if path.exists():
            with open(path, 'a') as f:
                info = input("Enter the data you want to append to the file: ")
                f.write(info)
        else:
            print("File does not exist.")

    except Exception as e:
        print("An error occured while updating the file:",e)

def read_file():
    try:
        read_file_folder()
        name = input("Enter the name of the file to read: ")
        path = Path(name)
        if path.exists():
            with open(path, 'r') as f:
                print(f.read())
        else:
            print("File does not exist.")
    except Exception as e:
        print("An error occured while reading the file:",e)

def delete_file():
    try:
        read_file_folder()
        name = input("Enter the name of the file to delete: ")
        path = Path(name)
        if path.exists():
            os.remove(path)
            print(f"{name} has been deleted.")
        else:
            print("File does not exist.")
    except Exception as e:
        print("An error occured while deleting the file:",e)


if __name__ == "__main__":
    while True:
        print("\nFile Handling Menu:")
        print("1. Create a file")
        print("2. Update a file")
        print("3. Read a file")
        print("4. Delete a file")
        print("5. Exit")

        choice = input("Enter your choice (1-5): ")

        if choice == '1':
            create_file()
        elif choice == '2':
            update_file()
        elif choice == '3':
            read_file()
        elif choice == '4':
            delete_file()
        elif choice == '5':
            break
        else:
            print("Invalid choice. Please try again.")