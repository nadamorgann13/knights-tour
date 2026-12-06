"""
Input validation for the GUI controls (board size + algorithm choice).

Every function raises ValueError with a user-friendly message,
so the GUI can show it directly in a messagebox.
"""

# Algorithms the user can choose from (shown in the dropdown, in this order).
ALGORITHM_CHOICES = [
    "Backtracking",
    "Genetic Algorithm",
    "Memetic Algorithm",
]

# Placeholder shown in the dropdown before the user picks anything.
ALGORITHM_PLACEHOLDER = "Select an algorithm..."

# Absolute limits for the board size field.
MIN_BOARD_SIZE = 1
MAX_BOARD_SIZE = 20

# Above these sizes an algorithm becomes slow / unreliable in practice,
# so the GUI asks the user to confirm before running.
# (Backtracking uses Warnsdorff ordering and is fast up to MAX_BOARD_SIZE.)
PRACTICAL_LIMITS = {
    "Backtracking": MAX_BOARD_SIZE,
    "Genetic Algorithm": 8,
    "Memetic Algorithm": 8,
}

# Board sizes for which no open Knight's Tour exists.
NO_TOUR_SIZES = {2, 3, 4}


def parse_board_size(raw):
    """
    Convert the text typed by the user into a valid board size.

    Rejects: empty input, letters/symbols, decimals,
    negative numbers, zero, and values above MAX_BOARD_SIZE.
    """

    text = "" if raw is None else str(raw).strip()

    if text == "":
        raise ValueError("Please enter the board size (N).")

    if text.startswith("-"):
        raise ValueError("Board size cannot be negative. Enter a positive whole number.")

    if "." in text or "," in text:
        raise ValueError("Board size must be a whole number (no decimals).")

    if not text.isascii() or not text.isdigit():
        raise ValueError("Board size must contain digits only (e.g. 5 or 8).")

    n = int(text)

    if n == 0:
        raise ValueError("Board size cannot be zero. Enter a number from "
                         f"{MIN_BOARD_SIZE} to {MAX_BOARD_SIZE}.")

    if n > MAX_BOARD_SIZE:
        raise ValueError(f"Board size {n} is too large to run and display. "
                         f"Please choose N from {MIN_BOARD_SIZE} to {MAX_BOARD_SIZE}.")

    return n


def validate_algorithm_choice(choice):
    """Make sure the user picked one of the supported algorithms."""

    name = "" if choice is None else str(choice).strip()

    if name == "" or name == ALGORITHM_PLACEHOLDER:
        raise ValueError("Please select an algorithm before running.")

    if name not in ALGORITHM_CHOICES:
        raise ValueError(f"Unknown algorithm: {name}")

    return name


def size_warning(n, algorithm):
    """
    Return a warning message if this board size is impractical
    for the chosen algorithm, otherwise None.
    """

    limit = PRACTICAL_LIMITS.get(algorithm, MAX_BOARD_SIZE)

    if n > limit:
        return (f"{algorithm} may take a long time on a {n} x {n} board "
                f"and may not find a complete tour (recommended N <= {limit}).\n\n"
                "Do you want to run it anyway?")

    return None