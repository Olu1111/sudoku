import pygame
import random

pygame.init()
pygame.font.init()

pygame.display.set_caption("Sudoku")
WIDTH, HEIGHT = 540, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))


def is_valid(grid, row, col, num):
    """Check if placing num at grid[row][col] is valid according to sudoku rules."""
    # Check row
    if num in grid[row]:
        return False
    
    # Check column
    if num in [grid[i][col] for i in range(9)]:
        return False
    
    # Check 3x3 box
    box_row, box_col = 3 * (row // 3), 3 * (col // 3)
    for i in range(box_row, box_row + 3):
        for j in range(box_col, box_col + 3):
            if grid[i][j] == num:
                return False
    
    return True


def fill_grid(grid):
    """Recursively fill the grid with valid numbers."""
    # Find next empty cell
    for row in range(9):
        for col in range(9):
            if grid[row][col] == 0:
                # Try random numbers 1-9
                numbers = list(range(1, 10))
                random.shuffle(numbers)
                
                for num in numbers:
                    if is_valid(grid, row, col, num):
                        grid[row][col] = num
                        if fill_grid(grid):
                            return True
                        grid[row][col] = 0
                
                return False
    
    return True


def generate_sudoku_grid():
    """Generate a random valid sudoku grid."""
    grid = [[0 for _ in range(9)] for _ in range(9)]
    fill_grid(grid)
    return grid


def remove_numbers(grid, difficulty="medium"):
    """Remove numbers from the grid to create the puzzle.
    
    Difficulty levels:
    - easy: remove ~30 numbers
    - medium: remove ~40 numbers
    - hard: remove ~50 numbers
    """
    grid_copy = [row[:] for row in grid]
    
    difficulty_map = {"easy": 30, "medium": 40, "hard": 50}
    num_to_remove = difficulty_map.get(difficulty, 40)
    
    cells = [(i, j) for i in range(9) for j in range(9)]
    random.shuffle(cells)
    
    removed = 0
    for row, col in cells:
        if removed >= num_to_remove:
            break
        
        temp = grid_copy[row][col]
        grid_copy[row][col] = 0
        removed += 1
    
    return grid_copy


def create_sudoku_puzzle(difficulty="medium"):
    """Create a complete sudoku puzzle with given difficulty."""
    complete_grid = generate_sudoku_grid()
    puzzle_grid = remove_numbers(complete_grid, difficulty)
    return puzzle_grid, complete_grid

font1 = pygame.font.SysFont("comicsans", 40)
font2 = pygame.font.SysFont("comicsans", 20)
font_title = pygame.font.SysFont("comicsans", 60)

x = 0
y = 0
dif = 500 / 9
grid = None
solution = None
val = 0
difficulty = None
notes = None  # Store notes for each cell (set of numbers 1-9)
notes_mode = False  # Toggle between number entry and notes mode

def get_cord(pos):
    global x, y
    x = pos[0] // dif
    y = pos[1] // dif

def draw_box():
    for i in range(2):
        pygame.draw.line(screen, (255, 0, 0), (x * dif + i * dif, y * dif), (x * dif + i * dif, y * dif + dif), 3)
        pygame.draw.line(screen, (255, 0, 0), (x * dif, y * dif + i * dif), (x * dif + dif, y * dif + i * dif), 3)
    
def draw():
    for i in range(9):
        for j in range(9):
            if grid[i][j] != 0:
                text = font1.render(str(grid[i][j]), 1, (0, 0, 0))
                text_rect = text.get_rect(center=(j * dif + dif / 2, i * dif + dif / 2))
                screen.blit(text, text_rect)
    
    for i in range(10):
        if i % 3 == 0:
            pygame.draw.line(screen, (0, 0, 0), (0, i * dif), (500, i * dif), 4)
            pygame.draw.line(screen, (0, 0, 0), (i * dif, 0), (i * dif, 500), 4)
        else:
            pygame.draw.line(screen, (0, 0, 0), (0, i * dif), (500, i * dif), 1)
            pygame.draw.line(screen, (0, 0, 0), (i * dif, 0), (i * dif, 500), 1)

def draw_val(val):
    text = font1.render(str(val), 1, (0, 0, 255))
    text_rect = text.get_rect(center=(x * dif + dif / 2, y * dif + dif / 2))
    screen.blit(text, text_rect)

def draw_notes():
    """Draw notes for all cells."""
    font_notes = pygame.font.SysFont("comicsans", 12)
    for i in range(9):
        for j in range(9):
            if grid[i][j] == 0 and (i, j) in notes:
                cell_notes = sorted(notes[(i, j)])
                # Draw notes in a 3x3 grid within the cell
                for idx, note in enumerate(cell_notes):
                    note_row = idx // 3
                    note_col = idx % 3
                    x_pos = j * dif + 5 + note_col * (dif / 3)
                    y_pos = i * dif + 5 + note_row * (dif / 3)
                    text = font_notes.render(str(note), 1, (173, 216, 230))
                    screen.blit(text, (x_pos, y_pos))

def raise_error():
    text = font2.render("Invalid Move", 1, (255, 0, 0))
    screen.blit(text, (20, 550))

def instruction():
    mode_text = "NOTES MODE" if notes_mode else "NUMBER MODE"
    text1 = font2.render(f"Click on a cell | {mode_text}", 1, (0, 0, 0))
    text2 = font2.render("Press 'S' to solve | 'R' to restart | 'N' to toggle notes", 1, (0, 0, 0))
    screen.blit(text1, (20, 520))
    screen.blit(text2, (20, 550))


def is_grid_complete(grid):
    """Check if the sudoku grid is completely and correctly filled."""
    for row in grid:
        if 0 in row:
            return False
    
    for row in range(9):
        for col in range(9):
            num = grid[row][col]
            # Temporarily remove the number to validate
            grid[row][col] = 0
            if not is_valid(grid, row, col, num):
                grid[row][col] = num
                return False
            grid[row][col] = num
    
    return True


def solve_sudoku(grid):
    """Solve the sudoku puzzle using backtracking."""
    for row in range(9):
        for col in range(9):
            if grid[row][col] == 0:
                for num in range(1, 10):
                    if is_valid(grid, row, col, num):
                        grid[row][col] = num
                        if solve_sudoku(grid):
                            return True
                        grid[row][col] = 0
                return False
    return True


def difficulty_screen():
    """Display difficulty selection screen."""
    global difficulty
    
    selected = 0
    difficulties = ["Easy", "Medium", "Hard"]
    choosing = True
    
    while choosing:
        screen.fill((255, 255, 255))
        
        title = font_title.render("Sudoku", 1, (0, 0, 0))
        title_rect = title.get_rect(center=(WIDTH // 2, 80))
        screen.blit(title, title_rect)
        
        instruction_text = font2.render("Select Difficulty:", 1, (0, 0, 0))
        screen.blit(instruction_text, (WIDTH // 2 - 100, 150))
        
        for i, diff in enumerate(difficulties):
            color = (0, 100, 255) if i == selected else (0, 0, 0)
            text = font1.render(diff, 1, color)
            text_rect = text.get_rect(center=(WIDTH // 2, 250 + i * 80))
            screen.blit(text, text_rect)
        
        hint = font2.render("Use UP/DOWN arrows to select, ENTER to confirm", 1, (100, 100, 100))
        screen.blit(hint, (20, 550))
        
        pygame.display.update()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(difficulties)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(difficulties)
                elif event.key == pygame.K_RETURN:
                    difficulty = difficulties[selected].lower()
                    choosing = False
    
    return True


def restart_game():
    """Restart the game with the same difficulty."""
    global grid, solution, x, y, notes, notes_mode
    
    puzzle, sol = create_sudoku_puzzle(difficulty)
    grid = puzzle
    solution = sol
    x = 0
    y = 0
    notes = {}
    notes_mode = False


def run_game():
    """Main game loop."""
    global grid, x, y, val, notes, notes_mode
    
    if not difficulty_screen():
        pygame.quit()
        return
    
    # Initialize game with selected difficulty
    restart_game()
    
    clock = pygame.time.Clock()
    run = True
    error = False
    error_timer = 0
    
    while run:
        clock.tick(60)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                get_cord(event.pos)
                error = False
            
            if event.type == pygame.KEYDOWN:
                if event.unicode.isdigit() and 1 <= int(event.unicode) <= 9:
                    val = int(event.unicode)
                    cell_pos = (int(y), int(x))
                    
                    if notes_mode:
                        # Toggle note in notes mode
                        if cell_pos not in notes:
                            notes[cell_pos] = set()
                        
                        if val in notes[cell_pos]:
                            notes[cell_pos].remove(val)
                        else:
                            notes[cell_pos].add(val)
                        
                        # Clear empty note sets
                        if not notes[cell_pos]:
                            del notes[cell_pos]
                    else:
                        # Enter number in normal mode
                        if is_valid(grid, int(y), int(x), val):
                            grid[int(y)][int(x)] = val
                            # Clear notes for this cell when a number is placed
                            if cell_pos in notes:
                                del notes[cell_pos]
                            error = False
                        else:
                            error = True
                            error_timer = 60
                
                if event.key == pygame.K_s:
                    # Solve the puzzle
                    temp_grid = [row[:] for row in grid]
                    if solve_sudoku(temp_grid):
                        grid = temp_grid
                
                if event.key == pygame.K_r:
                    # Restart the game
                    restart_game()
                    error = False
                
                if event.key == pygame.K_n:
                    # Toggle notes mode
                    notes_mode = not notes_mode
                    error = False
                
                if event.key == pygame.K_DELETE or event.key == pygame.K_BACKSPACE:
                    if notes_mode:
                        # Clear notes for the cell
                        cell_pos = (int(y), int(x))
                        if cell_pos in notes:
                            del notes[cell_pos]
                    else:
                        grid[int(y)][int(x)] = 0
                    error = False
        
        # Update error timer
        if error_timer > 0:
            error_timer -= 1
        else:
            error = False
        
        # Draw everything
        screen.fill((255, 255, 255))
        
        draw()
        draw_notes()
        draw_box()
        
        if error:
            raise_error()
        
        instruction()
        
        # Check for completion
        if is_grid_complete(grid):
            text = font1.render("Puzzle Solved!", 1, (0, 200, 0))
            screen.blit(text, (150, 520))
        
        pygame.display.update()
    
    pygame.quit()


if __name__ == "__main__":
    run_game()

