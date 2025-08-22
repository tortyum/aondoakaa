from pathlib import Path   # Path makes it easier to work with folders/files
import json                # JSON lets us save/load accounts in a text format
from typing import Dict    # For type hints: Dict[str, dict]

# Where we save data
SAVE_DIR = Path("save")                # Folder to store game data
ACCOUNTS_FILE = SAVE_DIR / "accounts.json"  # The file where accounts are saved


def ensure_storage() -> None:
    """
    Make sure the save/ folder and accounts.json file exist.
    If the folder/file are missing, create them.
    """
    SAVE_DIR.mkdir(exist_ok=True)                # Create "save" folder if it doesn't exist
    if not ACCOUNTS_FILE.exists():               # If accounts.json is missing...
        ACCOUNTS_FILE.write_text("{}", encoding="utf-8")  # ...create it with empty {}


def load_accounts() -> Dict[str, dict]:
    """
    Load all accounts from accounts.json as a dictionary.
    If the file is missing or corrupted, return an empty {} instead of crashing.
    """
    ensure_storage()  # Make sure file exists before trying to read
    try:
        with ACCOUNTS_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)          # Convert JSON text -> Python dict
            if isinstance(data, dict):   # Check it’s really a dictionary
                return data
    except json.JSONDecodeError:
        # If the file has bad JSON (e.g. corrupted), ignore and return {}
        pass
    return {}  # Default: no accounts


def save_accounts(accounts: Dict[str, dict]) -> None:
    """
    Save the given accounts dictionary back into accounts.json.
    The file will be overwritten with a pretty indented JSON.
    """
    ensure_storage()  # Make sure folder/file exist
    with ACCOUNTS_FILE.open("w", encoding="utf-8") as f:
        json.dump(accounts, f, indent=2)  # Write the dictionary as JSON text


def merge_session_into_totals(account: dict) -> None:
    """
    Add session stats into the total stats, then reset session stats.
    Example: if session_wins=2 and wins=5 → after merge wins=7, session_wins=0.
    Expected keys on account:
      wins, losses, plays, session_wins, session_losses, session_plays
    """
    # Add current session counts to totals
    account["wins"]   = account.get("wins", 0)   + account.get("session_wins", 0)
    account["losses"] = account.get("losses", 0) + account.get("session_losses", 0)
    account["plays"]  = account.get("plays", 0)  + account.get("session_plays", 0)

    # Reset the session counters (since they’ve been counted into totals)
    account["session_wins"] = 0
    account["session_losses"] = 0
    account["session_plays"] = 0


# Run this file directly to test
if __name__ == "__main__":
    ensure_storage()
    print(f"Storage initialized at: {ACCOUNTS_FILE}")
