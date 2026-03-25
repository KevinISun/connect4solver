"""
Connect 4 AI Solver using Minimax with Memoization
"""

def board_to_key(board):
    """Convert board to a hashable tuple for memoization."""
    return tuple(tuple(row) for row in board)


def evaluate_board(board, player):
    """
    Evaluate the board position.
    Returns a score where higher is better for the given player.
    
    player: 1 (Red) or 2 (Yellow)
    """
    rows, cols = len(board), len(board[0])
    opponent = 3 - player  # If player is 1, opponent is 2; if player is 2, opponent is 1
    
    def count_threats(p):
        """Count scoring threats for player p."""
        score = 0
        
        # Check horizontal
        for row in range(rows):
            for col in range(cols - 3):
                window = [board[row][col + i] for i in range(4)]
                score += score_window(window, p)
        
        # Check vertical
        for col in range(cols):
            for row in range(rows - 3):
                window = [board[row + i][col] for i in range(4)]
                score += score_window(window, p)
        
        # Check diagonal (top-left to bottom-right)
        for row in range(rows - 3):
            for col in range(cols - 3):
                window = [board[row + i][col + i] for i in range(4)]
                score += score_window(window, p)
        
        # Check diagonal (bottom-left to top-right)
        for row in range(3, rows):
            for col in range(cols - 3):
                window = [board[row - i][col + i] for i in range(4)]
                score += score_window(window, p)
        
        return score
    
    def score_window(window, p):
        """Score a 4-piece window."""
        p_count = window.count(p)
        empty_count = window.count(0)
        opponent_count = window.count(opponent)
        
        if opponent_count > 0:
            return 0
        
        if p_count == 4:
            return 10000  # Win
        elif p_count == 3:
            return 50 if empty_count == 1 else 0
        elif p_count == 2:
            return 10 if empty_count == 2 else 0
        elif p_count == 1:
            return 1 if empty_count == 3 else 0
        
        # Center column bonus for empty squares
        if empty_count == 4:
            return 1
        
        return 0
    
    player_score = count_threats(player)
    opponent_score = count_threats(opponent)
    
    return player_score - opponent_score


def check_winner(board, player):
    """Check if the given player has won."""
    rows, cols = len(board), len(board[0])
    
    # Check horizontal
    for row in range(rows):
        for col in range(cols - 3):
            if all(board[row][col + i] == player for i in range(4)):
                return True
    
    # Check vertical
    for col in range(cols):
        for row in range(rows - 3):
            if all(board[row + i][col] == player for i in range(4)):
                return True
    
    # Check diagonal (top-left to bottom-right)
    for row in range(rows - 3):
        for col in range(cols - 3):
            if all(board[row + i][col + i] == player for i in range(4)):
                return True
    
    # Check diagonal (bottom-left to top-right)
    for row in range(3, rows):
        for col in range(cols - 3):
            if all(board[row - i][col + i] == player for i in range(4)):
                return True
    
    return False


def get_valid_moves(board):
    """Return list of valid column indices."""
    valid = []
    for col in range(len(board[0])):
        if board[0][col] == 0:  # Top row must be empty
            valid.append(col)
    return valid


def make_move(board, col, player):
    """
    Make a move in the given column and return the new board.
    Assumes the move is valid.
    """
    new_board = [row[:] for row in board]  # Deep copy
    rows = len(new_board)
    
    # Find the lowest empty row in this column
    for row in range(rows - 1, -1, -1):
        if new_board[row][col] == 0:
            new_board[row][col] = player
            return new_board
    
    return new_board


def minimax(board, depth, is_maximizing, player, memo, max_depth):
    """
    Minimax algorithm with memoization.
    
    board: current board state
    depth: current search depth
    is_maximizing: True if maximizing player (AI), False if minimizing (opponent)
    player: 1 (Red) or 2 (Yellow) - the AI player
    memo: memoization dictionary
    max_depth: maximum depth to search
    
    Returns: (score, best_column)
    """
    opponent = 3 - player
    
    # Memoization key
    board_key = board_to_key(board)
    memo_key = (board_key, depth, is_maximizing)
    
    if memo_key in memo:
        return memo[memo_key]
    
    # Terminal conditions
    if depth == 0:
        score = evaluate_board(board, player)
        memo[memo_key] = (score, None)
        return (score, None)
    
    # Check for winners
    if check_winner(board, player):
        score = 10000 + depth  # Prefer winning sooner (bonus for depth)
        memo[memo_key] = (score, None)
        return (score, None)
    
    if check_winner(board, opponent):
        score = -10000 - depth  # Prefer losing later (penalty for depth)
        memo[memo_key] = (score, None)
        return (score, None)
    
    # Check for draw (no valid moves)
    valid_moves = get_valid_moves(board)
    if not valid_moves:
        memo[memo_key] = (0, None)
        return (0, None)
    
    if is_maximizing:
        max_score = float('-inf')
        best_col = None
        
        for col in valid_moves:
            new_board = make_move(board, col, player)
            score, _ = minimax(new_board, depth - 1, False, player, memo, max_depth)
            
            if score > max_score:
                max_score = score
                best_col = col
        
        memo[memo_key] = (max_score, best_col)
        return (max_score, best_col)
    else:
        min_score = float('inf')
        best_col = None
        
        for col in valid_moves:
            new_board = make_move(board, col, opponent)
            score, _ = minimax(new_board, depth - 1, True, player, memo, max_depth)
            
            if score < min_score:
                min_score = score
                best_col = col
        
        memo[memo_key] = (min_score, best_col)
        return (min_score, best_col)


def get_best_move(board, player, difficulty):
    """
    Get the best move for the player at the given difficulty.
    
    difficulty: 1-6, where higher is harder (deeper search)
    
    Returns: column index (0-6)
    """
    # Map difficulty to search depth
    depth_map = {1: 2, 2: 3, 3: 4, 4: 5, 5: 6, 6: 7}
    max_depth = depth_map.get(difficulty, 4)
    
    memo = {}
    _, best_col = minimax(board, max_depth, True, player, memo, max_depth)
    
    # Fallback to first valid move if no move found
    if best_col is None:
        valid_moves = get_valid_moves(board)
        best_col = valid_moves[0] if valid_moves else 0
    
    return best_col
