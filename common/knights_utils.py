def create_board(n):
    """
    Create an empty N x N chessboard.
    0 means the square has not been visited.
    """
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("Board size must be a positive integer.")

    return [[0 for _ in range(n)] for _ in range(n)]


def is_valid_position(row, col, n):
    """Check if a position is inside the board boundaries."""
    return 0 <= row < n and 0 <= col < n


def print_board(board):
    """Print the board in a readable format."""
    for row in board:
        print(" ".join(f"{cell:3}" for cell in row))


def get_board_size(board):
    """Return the board size after checking that it is square."""
    if not board or any(len(row) != len(board) for row in board):
        raise ValueError("Board must be a non-empty square matrix.")

    return len(board)
KNIGHT_MOVES = [
    (2, 1),
    (2, -1),
    (-2, 1),
    (-2, -1),
    (1, 2),
    (1, -2),
    (-1, 2),
    (-1, -2)
]


def get_knight_moves(position):
    """
    Return all 8 possible knight moves
    relative to the current position.
    """
    row, col = position

    moves = []

    for dr, dc in KNIGHT_MOVES:
        new_row = row + dr
        new_col = col + dc

        moves.append((new_row, new_col))

    return moves


def get_legal_moves(board, position):
    """
    Return only moves that are inside
    the board boundaries.
    """
    n = get_board_size(board)

    legal_moves = []

    for row, col in get_knight_moves(position):

        if is_valid_position(row, col, n):
            legal_moves.append((row, col))

    return legal_moves


def get_unvisited_moves(board, position):
    """
    Return legal moves to squares
    that have not been visited yet.
    """
    unvisited_moves = []

    for row, col in get_legal_moves(board, position):

        if board[row][col] == 0:
            unvisited_moves.append((row, col))

    return unvisited_moves
def path_to_board(path, n):
    """
    Convert a path into a numbered chessboard.

    The first visited square = 1
    The second visited square = 2
    ...
    """

    board = create_board(n)

    for move_number, position in enumerate(path, start=1):

        row, col = position

        if not (0 <= row < n and 0 <= col < n):
            raise ValueError("Position is outside the board.")

        if board[row][col] != 0:
            raise ValueError("Path contains duplicate positions.")

        board[row][col] = move_number

    return board


def board_to_path(board):
    """
    Convert a numbered board back into a path.

    Positions are returned in visit order.
    """

    n = get_board_size(board)

    total = n * n

    positions = [None] * total

    for row in range(n):
        for col in range(n):

            number = board[row][col]

            if not isinstance(number, int) or isinstance(number, bool):
                raise ValueError("Board values must be integers.")

            if number == 0:
                continue

            if not 1 <= number <= total:
                raise ValueError("Invalid move number.")

            if positions[number - 1] is not None:
                raise ValueError("Duplicate move number.")

            positions[number - 1] = (row, col)

    # Reject missing move numbers or incomplete paths
    if any(position is None for position in positions):
        raise ValueError("Board does not contain a complete tour.")

    return positions


def get_move_number(path, position):
    """Return the visit number of a specific position."""

    try:
        return path.index(position) + 1

    except ValueError:
        return None
def is_knight_move(pos1, pos2):
    """Check whether the move between two positions is a knight move."""

    row1, col1 = pos1
    row2, col2 = pos2

    row_diff = abs(row2 - row1)
    col_diff = abs(col2 - col1)

    return (
        (row_diff == 2 and col_diff == 1)
        or
        (row_diff == 1 and col_diff == 2)
    )


def has_duplicates(path):
    """Check whether the path contains repeated positions."""

    return len(path) != len(set(path))


def validate_path_bounds(path, n):
    """Check that every position is inside the board."""

    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        return False

    for position in path:

        if (
            not isinstance(position, (tuple, list))
            or len(position) != 2
        ):
            return False

        row, col = position

        if (
            not isinstance(row, int)
            or isinstance(row, bool)
            or not isinstance(col, int)
            or isinstance(col, bool)
        ):
            return False

        if not is_valid_position(row, col, n):
            return False

    return True


def validate_knight_moves(path):
    """Check that all consecutive moves are valid knight moves."""

    for i in range(len(path) - 1):

        if not is_knight_move(path[i], path[i + 1]):
            return False

    return True


def is_complete_tour(path, n):
    """Check if all N*N squares have been visited."""

    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        return False

    if len(path) != n * n:
        return False

    if has_duplicates(path):
        return False

    return True


def validate_tour(path, n):
    """
    Perform complete validation of the Knight's Tour.

    The path must:
    1. Visit exactly N*N squares.
    2. Stay inside the board.
    3. Have no duplicates.
    4. Contain only valid knight moves.
    """

    if not validate_path_bounds(path, n):
        return False

    if has_duplicates(path):
        return False

    if not validate_knight_moves(path):
        return False

    if not is_complete_tour(path, n):
        return False

    return True