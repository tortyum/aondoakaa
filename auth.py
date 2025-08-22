# auth.py — login/register and password rules

import string
import random
from typing import Optional, Dict

from storage import load_accounts, save_accounts

# Password Validation 
def is_valid_password(pw: str) -> bool:
    """
    A valid password:
      - length <= 16
      - includes: lowercase, UPPERCASE, digit, and symbol
    """
    if len(pw) > 16:
        return False
    has_lower = any(c.islower() for c in pw)
    has_upper = any(c.isupper() for c in pw)
    has_digit = any(c.isdigit() for c in pw)
    has_symbol = any(c in string.punctuation for c in pw)
    return has_lower and has_upper and has_digit and has_symbol

# Generate Password
def generate_password(max_len: int = 16) -> str:
    """
    Generate a random password that ALWAYS meets the rules.
    Length is randomized between 8 and max_len (inclusive).
    """
    lower = random.choice(string.ascii_lowercase)
    upper = random.choice(string.ascii_uppercase)
    digit = random.choice(string.digits)
    symbol = random.choice(string.punctuation)

    length = random.randint(8, max_len)
    pool = string.ascii_letters + string.digits + string.punctuation
    remaining = [random.choice(pool) for _ in range(length - 4)]
    pwd_list = [lower, upper, digit, symbol] + remaining
    random.shuffle(pwd_list)
    return "".join(pwd_list)


# Temporary Account Creation
def blank_account(username: str, password: str, name: str) -> dict:
    """Create a new account dictionary with counters set to 0."""
    return {
        "name": name,
        "username": username,
        "password": password,
        "wins": 0,
        "losses": 0,
        "plays": 0,
        "session_wins": 0,
        "session_losses": 0,
        "session_plays": 0,
    }


def ask_continue(prompt: str = "Keep trying? (y/n): ") -> bool:
    """Ask user if they want to continue after hitting retry limits."""
    while True:
        ans = input(prompt).strip().lower()
        if ans in {"y", "yes"}:
            return True
        if ans in {"n", "no"}:
            return False
        print("Please enter y or n.")


# Login / Register flows
def login_flow(accounts: Dict[str, dict]) -> Optional[dict]:
    """
    Interactive login.
    Returns the account dict on success, or None if the user backs out.
    """

    tries = 5
    while True:
        username = input("Username: ").strip()
        if username in accounts:
            break
        print("Username not found.")
        tries -= 1
        if tries == 0:
            if ask_continue():
                tries = 5
            else:
                return None

    tries = 5
    while True:
        pw = input("Password: ")
        if accounts[username]["password"] == pw:
            print(f"Welcome back, {accounts[username]['name']}!")
            return accounts[username]
        print("Incorrect password.")
        tries -= 1
        if tries == 0:
            if ask_continue():
                tries = 5
            else:
                return None


def register_flow(accounts: Dict[str, dict]) -> Optional[dict]:
    """
    Interactive registration.
    Returns the new account dict on success, or None if the user backs out.
    """
    tries = 5
    while True:
        username = input("Choose a username: ").strip()
        if username and username not in accounts:
            break
        print("That username is taken or invalid.")
        tries -= 1
        if tries == 0:
            if ask_continue():
                tries = 5
            else:
                return None

    while True:
        choice = input("Password: manual (m) or auto (a)? ").strip().lower()
        if choice in {"m", "a"}:
            break
        print("Please type 'm' or 'a'.")

    if choice == "m":
        tries = 5
        while True:
            pw = input("Enter password (<=16 chars; needs lower/UPPER/digit/symbol): ")
            if is_valid_password(pw):
                password = pw
                break
            print("Password invalid.")
            tries -= 1
            if tries == 0:
                if ask_continue():
                    tries = 5
                else:
                    return None
    else:
        password = generate_password()
        print(f"Generated password: {password}")

    name = input("Enter display name: ").strip() or username

    acc = blank_account(username, password, name)
    accounts[username] = acc
    save_accounts(accounts)
    print("Registration complete!")
    return acc


if __name__ == "__main__":

    pw = generate_password()
    print("Generated:", pw)
    print("Valid?   ", is_valid_password(pw))

    accs = load_accounts()
    print(f"Accounts in storage: {len(accs)}")
