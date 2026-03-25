"""
Connect 4 Game with AI Solver
Played in the terminal with 7 columns and 6 rows
"""

import solver


# ============================================================================
# BOARD LOGIC
# ============================================================================

def create_board(rows=6, cols=7):
    """Create an empty board."""
    return [[0 for _ in range(cols)] for _ in range(rows)]


def is_valid_move(board, col):
    """Check if a move is valid (column not full)."""
    return board[0][col] == 0


def make_move_game(board, col, player):
    """Make a move and return the new board. Assumes move is valid."""
    new_board = [row[:] for row in board]
    rows = len(new_board)
    
    # Find the lowest empty row in this column
    for row in range(rows - 1, -1, -1):
        if new_board[row][col] == 0:
            new_board[row][col] = player
            return new_board
    
    return new_board


def get_valid_moves_game(board):
    """Return list of valid column indices."""
    valid = []
    for col in range(len(board[0])):
        if is_valid_move(board, col):
            valid.append(col)
    return valid


def is_board_full(board):
    """Check if the board is full (draw condition)."""
    return len(get_valid_moves_game(board)) == 0


def check_winner_game(board, player):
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


# ============================================================================
# DISPLAY
# ============================================================================

def display_board(board, red_char='🔴', yellow_char='🟡', empty_char='⚫'):
    """Display the board in the terminal."""
    rows, cols = len(board), len(board[0])
    
    print("\n" + "=" * (cols * 2 + 1))
    for row in range(rows):
        print("|", end="")
        for col in range(cols):
            cell = board[row][col]
            if cell == 1:
                print(red_char, end="")
            elif cell == 2:
                print(yellow_char, end="")
            else:
                print(empty_char, end="")
            print("|", end="")
        print()
    
    print("=" * (cols * 2 + 1))
    print(" ", end="")
    for col in range(cols):
        print(f" {col}", end="")
    print("\n")


# ============================================================================
# GAME STATE
# ============================================================================

class GameState:
    """Manages the game state."""
    
    def __init__(self, rows=6, cols=7):
        self.rows = rows
        self.cols = cols
        self.board = create_board(rows, cols)
        self.current_player = 1  # 1 = Red, 2 = Yellow
        self.game_mode = None  # 'hvai', 'hvh', 'aiai'
        self.red_is_human = True
        self.yellow_is_human = True
        self.red_difficulty = 3
        self.yellow_difficulty = 3
        self.game_over = False
        self.winner = None
        self.move_count = 0
    
    def get_player_name(self, player):
        """Get the name of the player (Red/Yellow)."""
        return "Red" if player == 1 else "Yellow"
    
    def is_current_player_ai(self):
        """Check if the current player is an AI."""
        if self.current_player == 1:
            return not self.red_is_human
        else:
            return not self.yellow_is_human
    
    def get_current_player_difficulty(self):
        """Get the difficulty of the current AI player."""
        if self.current_player == 1:
            return self.red_difficulty
        else:
            return self.yellow_difficulty
    
    def make_move(self, col):
        """Make a move in the given column."""
        if not is_valid_move(self.board, col):
            return False
        
        self.board = make_move_game(self.board, col, self.current_player)
        self.move_count += 1
        
        # Check for winner
        if check_winner_game(self.board, self.current_player):
            self.game_over = True
            self.winner = self.current_player
            return True
        
        # Check for draw
        if is_board_full(self.board):
            self.game_over = True
            self.winner = None  # Draw
            return True
        
        # Switch player
        self.current_player = 3 - self.current_player
        return True
    
    def get_ai_move(self):
        """Get the best move for the current AI player."""
        difficulty = self.get_current_player_difficulty()
        col = solver.get_best_move(self.board, self.current_player, difficulty)
        return col
    
    def reset(self):
        """Reset the game."""
        self.board = create_board(self.rows, self.cols)
        self.current_player = 1
        self.game_over = False
        self.winner = None
        self.move_count = 0


# ============================================================================
# GAME LOOP
# ============================================================================

def play_human_move(game_state):
    """Get and execute a move from a human player."""
    player_name = game_state.get_player_name(game_state.current_player)
    
    while True:
        try:
            col = int(input(f"{player_name}'s turn. Enter column (0-6): "))
            if col < 0 or col > 6:
                print("Column must be 0-6. Try again.")
                continue
            if not is_valid_move(game_state.board, col):
                print("Column is full. Try another.")
                continue
            
            game_state.make_move(col)
            break
        except ValueError:
            print("Invalid input. Enter a number 0-6.")


def play_ai_move(game_state):
    """Get and execute a move from an AI player."""
    player_name = game_state.get_player_name(game_state.current_player)
    difficulty = game_state.get_current_player_difficulty()
    
    print(f"{player_name}'s turn (AI - Difficulty {difficulty})...")
    col = game_state.get_ai_move()
    print(f"{player_name} plays column {col}")
    game_state.make_move(col)


def game_loop(game_state):
    """Run the main game loop."""
    print("\n" + "=" * 40)
    print("CONNECT 4 - Game Start!")
    print("=" * 40)
    
    while not game_state.game_over:
        display_board(game_state.board)
        
        if game_state.is_current_player_ai():
            play_ai_move(game_state)
        else:
            play_human_move(game_state)
    
    display_board(game_state.board)
    
    if game_state.winner is None:
        print("Game Over! It's a DRAW!")
    else:
        winner_name = game_state.get_player_name(game_state.winner)
        print(f"Game Over! {winner_name} WINS!")
    
    print(f"Total moves: {game_state.move_count}\n")


# ============================================================================
# MENU
# ============================================================================

def setup_game_mode():
    """Let the user choose the game mode."""
    print("\n" + "=" * 40)
    print("CONNECT 4")
    print("=" * 40)
    print("\nChoose game mode:")
    print("1. Human vs AI")
    print("2. Human vs Human")
    print("3. AI vs AI")
    
    while True:
        choice = input("\nEnter choice (1-3): ").strip()
        if choice == "1":
            return "hvai"
        elif choice == "2":
            return "hvh"
        elif choice == "3":
            return "aiai"
        else:
            print("Invalid choice. Enter 1, 2, or 3.")


def setup_player_colors(game_mode):
    """Let the user choose colors."""
    print("\nAssign colors:")
    print("1. Human = Red, AI/Other = Yellow")
    print("2. Human = Yellow, AI/Other = Red")
    
    while True:
        choice = input("\nEnter choice (1-2): ").strip()
        if choice == "1":
            return 1  # Human is Red
        elif choice == "2":
            return 2  # Human is Yellow
        else:
            print("Invalid choice. Enter 1 or 2.")


def setup_difficulty(player_name):
    """Let the user choose difficulty for an AI player."""
    print(f"\nSet difficulty for {player_name} (1-6, where 6 is hardest):")
    
    while True:
        try:
            diff = int(input("Enter difficulty (1-6): ").strip())
            if 1 <= diff <= 6:
                return diff
            else:
                print("Difficulty must be 1-6.")
        except ValueError:
            print("Invalid input. Enter a number 1-6.")


def setup_aiai_difficulties():
    """Get difficulties for both AI players in AI vs AI mode."""
    red_difficulty = setup_difficulty("Red AI")
    yellow_difficulty = setup_difficulty("Yellow AI")
    return red_difficulty, yellow_difficulty


def setup_game(game_state):
    """Set up the game based on player choices."""
    game_mode = setup_game_mode()
    game_state.game_mode = game_mode
    
    if game_mode == "hvai":
        human_color = setup_player_colors("hvai")
        ai_color = 3 - human_color  # 1 or 2
        
        game_state.red_is_human = (human_color == 1)
        game_state.yellow_is_human = (human_color == 2)
        
        if ai_color == 1:
            game_state.red_difficulty = setup_difficulty("Red AI")
        else:
            game_state.yellow_difficulty = setup_difficulty("Yellow AI")
    
    elif game_mode == "hvh":
        # Both are human, no AI difficulty needed
        game_state.red_is_human = True
        game_state.yellow_is_human = True
    
    elif game_mode == "aiai":
        # Both are AI
        red_diff, yellow_diff = setup_aiai_difficulties()
        game_state.red_is_human = False
        game_state.yellow_is_human = False
        game_state.red_difficulty = red_diff
        game_state.yellow_difficulty = yellow_diff
        print(f"Red AI: Difficulty {red_diff}")
        print(f"Yellow AI: Difficulty {yellow_diff}")


def main():
    """Main entry point."""
    while True:
        game_state = GameState()
        setup_game(game_state)
        game_loop(game_state)
        
        play_again = input("Play again? (y/n): ").strip().lower()
        if play_again != 'y':
            print("Thanks for playing Connect 4!")
            break


if __name__ == "__main__":
    main()
