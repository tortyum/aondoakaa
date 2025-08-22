# game.py — one round of console Hangman

from typing import Callable, Set
import string

# 7 ASCII stages (index = mistakes made)
HANGMAN_PICS = [
    r"""
     +---+
     |   |
         |
         |
         |
         |
    =========
    """,
    r"""
     +---+
     |   |
     O   |
         |
         |
         |
    =========
    """,
    r"""
     +---+
     |   |
     O   |
     |   |
         |
         |
    =========
    """,
    r"""
     +---+
     |   |
     O   |
    /|   |
         |
         |
    =========
    """,
    r"""
     +---+
     |   |
     O   |
    /|\  |
         |
         |
    =========
    """,
    r"""
     +---+
     |   |
     O   |
    /|\  |
    /    |
         |
    =========
    """,
    r"""
     +---+
     |   |
     O   |
    /|\  |
    / \  |
         |
    =========
    """,
]

MAX_LIVES = 6  # mistakes allowed


def display_state(secret: str, guesses: Set[str], lives_left: int) -> None:
    """Print the current ASCII stage, masked word, guesses, and lives."""
    stage = MAX_LIVES - lives_left
    stage = max(0, min(stage, len(HANGMAN_PICS) - 1))
    print(HANGMAN_PICS[stage])

    masked = " ".join(ch if ch in guesses else "_" for ch in secret)
    print(f"Word: {masked}")

    tried = " ".join(sorted(guesses)) if guesses else "(none)"
    print(f"Guessed letters: {tried}")
    print(f"Lives left: {lives_left}")
    print("-")


def _ask_letter() -> str:
    """Prompt the user until they enter a single a–z letter."""
    while True:
        raw = input("Enter a letter: ").strip().lower()
        if len(raw) == 1 and raw in string.ascii_lowercase:
            return raw
        print("Please enter a single alphabetic letter (a-z).")


def play_round(get_word_fn: Callable[[], str] | None = None) -> bool:
    """
    Play one round of Hangman.
    Returns True if the player wins, False if they lose.
    """
    if get_word_fn is None:
        from words import get_random_word

        get_word_fn = get_random_word

    secret = get_word_fn().lower()
    lives = MAX_LIVES
    guesses: Set[str] = set()

    # print(f"(Hint) The word has {len(secret)} letters.")

    while lives > 0:
        display_state(secret, guesses, lives)
        guess = _ask_letter()

        if guess in guesses:
            print("You already guessed that letter. Try another.\n")
            continue

        guesses.add(guess)

        if guess in secret:
            if all(ch in guesses for ch in set(secret)):
                display_state(secret, guesses, lives)
                print("🎉 You guessed the word! You win!\n")
                return True
        else:
            lives -= 1
            if lives == 0:
                display_state(secret, guesses, lives)
                print(f"💀 Out of lives! The word was: {secret}\n")
                return False

    return False


if __name__ == "__main__":
    # Manual test — plays one round using words.get_random_word()
    result = play_round()
    print("Result:", "WIN" if result else "LOSS")
