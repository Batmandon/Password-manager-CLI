import sqlite3
import hashlib
import getpass
from datetime import datetime
def create_database():
    conn = sqlite3.connect('passwords.db')
    cursor = conn.cursor()

    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
               id INTEGER PRIMARY KEY,
               master TEXT NOT NULL
               )''')    

    cursor.execute('''CREATE TABLE IF NOT EXISTS passwords (
               id INTEGER PRIMARY KEY,
               username TEXT NOT NULL,
               website TEXT NOT NULL,
               password TEXT NOT NULL,
               category TEXT NOT NULL
               
               )''')
    
    conn.commit()
    conn.close()

def hash_password(password):
    # master = input("Enter your master password: ")
    hashed = hashlib.sha256(password.encode()).hexdigest()
    return hashed

def encrypt_password(password):
    encrypted = ""
    for char in password:
        encrypted += chr(ord(char) +3)
    return encrypted

def decrypt_password(encrypted):
    result = ""
    for char in encrypted:
        result += chr(ord(char) -3)
    return result

def master_password_exits():
    conn = sqlite3.connect('passwords.db')
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0

def set_master_password():
    # Step 1: Get password
    password = getpass.getpass("Set your master password: ")
    confirm = getpass.getpass("Confirm password: ")

    # Step2: Check if match
    if password != confirm:
        print("Passwords don't match!")
        return False
    
    # Step3: Check length (minimum6)
    if len(password) < 6:
        print("Password too short!, Minimum 6 characters")
        return False
    
    hashed = hash_password(password)

    conn = sqlite3.connect('passwords.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (master) VALUES (?)",(hashed,))
    conn.commit()
    conn.close()

    print("Master password set successfully!")
    return True

def verify_master_password():
    conn = sqlite3.connect('passwords.db')
    cursor = conn.cursor()
    cursor.execute("SELECT master FROM users WHERE id = 1")
    result = cursor.fetchone()
    conn.close()
    
    if not result:
        return False
    
    stored_hash = result[0]

    for attempt in range(3):
        password = getpass.getpass("Enter master password: ")
        if hash_password(password) == stored_hash:
            print("Access granted!")
            return True
        else:
            remaining = 2 - attempt
            if remaining > 0:
                print(f"Wrong password! {remaining} attempts left")

    print("Access denied!")
    return False           
    
def add_password():
    username = input("Enter your username: ")
    website = input("Enter your website name: ")
    password = input("Enter your password: ")
    category = input("Category (or Enter for General): ") or "General"

    encrypted = encrypt_password(password)

    conn = sqlite3.connect('passwords.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO passwords (username,website,password,category) VALUES (?,?,?,?)",
        (username, website, encrypted, category)
    )
    conn.commit()
    conn.close()

    print("Password saved successfully")

def view_passwords():
    conn = sqlite3.connect('passwords.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM passwords")
    all_passwords = cursor.fetchall()
    conn.close()

    if not all_passwords:
        print("No password saved yet!")
        return
    
    print("\n" + "="*70)
    print(f"{'ID':<5} {'Website':<20} {'Username':<30} {'Category':<10}")
    print("="*70)

    for pwd in all_passwords:
        print(f"{pwd[0]:<5} {pwd[2]:<20} {pwd[1]:<30} {pwd[4]:<10}")
    
    print("="*70)
    
    choice = int(input("Enter id to view password: "))
    if choice:
        show_password_detail(choice)

def show_password_detail(pwd_id):
    conn = sqlite3.connect('passwords.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM passwords WHERE id = ?", (pwd_id,))
    pwd = cursor.fetchone()
    conn.close()

    if not pwd:
        print("Not Found!")
        return
    
    result = decrypt_password(pwd[3])
    print("\n" + "="*50)
    print(f"Website: {pwd[2]}")
    print(f"Username: {pwd[1]}")
    print(f"Password: {result}")
    print(f"Category: {pwd[4]}")
    print("="*50)

def main():
    create_database()

    if not master_password_exits():
        print("\n=== First Time Setup ===")
        set_master_password()
    
    print("\n=== Login ===")
    if not verify_master_password():
        return

    while True:
        print("\n" + "="*40)
        print("PASSWORD MANAGER")
        print("="*40)
        print("1. Add Password")
        print("2. View Passwords")
        print("3. Exit")
        print("="*40)
        
        choice = input("Choose: ")
        
        if choice == '1':
            add_password()
        elif choice == '2':
            view_passwords()
        elif choice == '3':
            print("Goodbye!")
            break
        else:
            print("Invalid choice!")

if __name__ == "__main__":
    main()
