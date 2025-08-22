import random

# If the online helper isn't available or fails, we use this list:
FALLBACK_WORDS = [
    "python",
    "variable",
    "function",
    "loop",
    "string",
    "console",
    "hangman",
    "random",
    "boolean",
    "integer",
    "module",
    "import",
    "object",
    "list",
    "tuple",
    "dictionary",
    "program",
]

# Try to import the online helper if it exists (retrieve_word(length: int) -> str)
try:
    from retrieve_word_fn import retrieve_word as _retrieve_word
except Exception:
    _retrieve_word = None  # We'll know we must use the fallback list

# The API requires: 4 <= length <= 13 (strictly below 14, strictly above 3)
_MIN_LEN, _MAX_LEN = 4, 13


def _choose_length() -> int:
    """Pick a reasonable word length for the game (4..10)."""
    return random.randint(4, 10)


def _is_valid_word(word: str, length: int) -> bool:
    """Basic sanity checks for any word we return."""
    return isinstance(word, str) and word.isalpha() and len(word) == length


def get_random_word(length: int | None = None) -> str:
    """
    Return a random lowercase word. Tries the online helper first (if available),
    otherwise uses the fallback list. Guaranteed to return some word.
    """
    # 1) choose a length that's acceptable to the helper (4..13)
    if length is None:
        length = _choose_length()
    length = max(_MIN_LEN, min(_MAX_LEN, int(length)))  # clamp to valid range

    # 2) try the helper if available
    if _retrieve_word is not None:
        try:
            word = _retrieve_word(length)
            if _is_valid_word(word, length):
                return word.lower()
        except Exception:
            # If the network fails or the helper raises, fall back gracefully
            pass

    # 3) fallback list: try to match the desired length first
    candidates = [w for w in FALLBACK_WORDS if len(w) == length]
    if not candidates:
        candidates = FALLBACK_WORDS[:]  # if no exact match, just use any
    return random.choice(candidates).lower()


if __name__ == "__main__":
    # Quick manual test: print a few words
    for _ in range(5):
        print(get_random_word())
