from typing import Optional, Dict
from storage import (
    ensure_storage,
    load_accounts,
    save_accounts,
    merge_session_into_totals,
)
from auth import login_flow, register_flow
from game import play_round


# Guest profile (not persisted)
def new_guest() -> dict:
    """Create a fresh Guest session profile."""
    name = input("Enter your name (Guest): ").strip() or "Guest"
    return {
        "name": name,
        "session_wins": 0,
        "session_losses": 0,
        "session_plays": 0,
    }


def show_guest_menu() -> None:
    print(
        """
===== HANGMAN =====
1) Quick Game
2) Login
3) Register
4) Exit
"""
    )


def show_logged_in_menu(username: str, display_name: str) -> None:
    print(
        f"""
===== HANGMAN (Logged in as {display_name} / @{username}) =====
1) Play Game
2) Logout
3) Exit
"""
    )


def transfer_guest_session_to_account(guest: dict, account: dict) -> None:
    """Carry over guest session progress to the logged-in account's session."""
    account["session_wins"] += guest.get("session_wins", 0)
    account["session_losses"] += guest.get("session_losses", 0)
    account["session_plays"] += guest.get("session_plays", 0)


# Main menu loop
def run() -> None:
    accounts: Dict[str, dict] = load_accounts()
    guest = new_guest()
    logged_in: Optional[dict] = None

    while True:
        if logged_in is None:
            # ------- Guest Menu -------
            show_guest_menu()
            choice = input("Choose an option (1-4): ").strip()

            if choice == "1":
                # Quick Game (guest)
                result = play_round()
                guest["session_plays"] += 1
                if result:
                    guest["session_wins"] += 1
                else:
                    guest["session_losses"] += 1

            elif choice == "2":
                # Login flow
                acc = login_flow(accounts)
                if acc is not None:
                    transfer_guest_session_to_account(guest, acc)
                    logged_in = acc
                    print("Logged in. Guest progress added to your session.\n")

            elif choice == "3":
                # Register flow
                acc = register_flow(accounts)
                if acc is not None:
                    transfer_guest_session_to_account(guest, acc)
                    logged_in = acc
                    print("Registered & logged in. Guest progress added to your session.\n")
                    # Save right away so the new account exists on disk
                    accounts[acc["username"]] = acc
                    save_accounts(accounts)

            elif choice == "4":
                # Exit as Guest (no persistence)
                print("Goodbye! (Guest session is not saved.)")
                break
            else:
                print("Please choose a valid option (1-4).\n")

        else:
            # ------- Logged-in Menu -------
            show_logged_in_menu(logged_in["username"], logged_in["name"])
            choice = input("Choose an option (1-3): ").strip()

            if choice == "1":
                # Play Game (logged-in)
                result = play_round()
                logged_in["session_plays"] += 1
                if result:
                    logged_in["session_wins"] += 1
                else:
                    logged_in["session_losses"] += 1

            elif choice == "2":
                # Logout: merge session -> totals, save to disk, switch to Guest
                merge_session_into_totals(logged_in)
                accounts[logged_in["username"]] = logged_in
                save_accounts(accounts)
                print("Logged out. Progress saved.\n")
                guest = new_guest()
                logged_in = None

            elif choice == "3":
                # Exit while logged-in: merge + save, then quit
                merge_session_into_totals(logged_in)
                accounts[logged_in["username"]] = logged_in
                save_accounts(accounts)
                print("Goodbye! Your progress has been saved.")
                break
            else:
                print("Please choose a valid option (1-3).\n")


# Entry point
if __name__ == "__main__":
    ensure_storage()
    run()
