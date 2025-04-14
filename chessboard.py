import pygame
import sys
import chess
import pygame_menu
from ai import minimax

pygame.init()

TILE_SIZE = 75
BOARD_SIZE = 8

WHITE = (255, 255, 255)
HUNTER_GREEN = (53, 94, 59)
HIGHLIGHT_COLOR = (255, 217, 102)

screen = pygame.display.set_mode((TILE_SIZE * BOARD_SIZE, TILE_SIZE * BOARD_SIZE))
pygame.display.set_caption('Chess Game')

chess_board = chess.Board()

piece_images = {
    chess.PAWN: pygame.image.load('PNGs/white_pawn.png'),
    chess.KNIGHT: pygame.image.load('PNGs/white_knight.png'),
    chess.BISHOP: pygame.image.load('PNGs/white_bishop.png'),
    chess.ROOK: pygame.image.load('PNGs/white_rook.png'),
    chess.QUEEN: pygame.image.load('PNGs/white_queen.png'),
    chess.KING: pygame.image.load('PNGs/white_king.png'),
    chess.PAWN + 6: pygame.image.load('PNGs/black_pawn.png'),
    chess.KNIGHT + 6: pygame.image.load('PNGs/black_knight.png'),
    chess.BISHOP + 6: pygame.image.load('PNGs/black_bishop.png'),
    chess.ROOK + 6: pygame.image.load('PNGs/black_rook.png'),
    chess.QUEEN + 6: pygame.image.load('PNGs/black_queen.png'),
    chess.KING + 6: pygame.image.load('PNGs/black_king.png'),
}

def draw_board(highlight_moves):
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            color = WHITE if (row + col) % 2 == 0 else HUNTER_GREEN
            if (col, row) in highlight_moves:
                color = HIGHLIGHT_COLOR
            pygame.draw.rect(screen, color, pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE))

def draw_pieces():
    for square in chess.SQUARES:
        piece = chess_board.piece_at(square)
        if piece:
            col, row = chess.square_file(square), chess.square_rank(square)
            screen.blit(piece_images[piece.piece_type + (6 if piece.color == chess.BLACK else 0)],
                        (col * TILE_SIZE + 10, (7 - row) * TILE_SIZE + 10))

def draw_game_result(text):
    font = pygame.font.Font(None, 48)
    label = font.render(text, True, (255, 50, 50))
    screen.blit(label, (40, TILE_SIZE * BOARD_SIZE // 2))

def promotion_menu():
    selected = {"piece": None}

    def set_promotion(piece_type):
        selected["piece"] = piece_type
        raise Exception("exit_menu")

    theme = pygame_menu.themes.THEME_DARK.copy()
    theme.title_font_size = 45
    theme.widget_font_size = 36
    theme.title_font_color = (255, 255, 0)
    theme.widget_font_color = (255, 255, 255)
    theme.background_color = (30, 30, 30)
    theme.widget_selection_effect = pygame_menu.widgets.NoneSelection()
    theme.title_background_color = (50, 50, 50)

    menu = pygame_menu.Menu('Choose Promotion', 400, 300, theme=pygame_menu.themes.THEME_GREEN)
    menu.add.button('Queen', set_promotion, chess.QUEEN)
    menu.add.button('Rook', set_promotion, chess.ROOK)
    menu.add.button('Bishop', set_promotion, chess.BISHOP)
    menu.add.button('Knight', set_promotion, chess.KNIGHT)

    try:
        menu.mainloop(screen)
    except:
        pass

    return selected["piece"]

def get_game_result():
    if chess_board.is_checkmate():
        winner = "White" if chess_board.turn == chess.BLACK else "Black"
        return f"Checkmate! {winner} wins."
    elif chess_board.is_stalemate():
        return "Draw by stalemate."
    elif chess_board.is_insufficient_material():
        return "Draw by insufficient material."
    elif chess_board.is_seventyfive_moves():
        return "Draw by 75-move rule."
    elif chess_board.is_fivefold_repetition():
        return "Draw by repetition."
    elif chess_board.is_game_over():
        return "Draw."
    return None

def make_ai_move():
    if chess_board.is_game_over():
        result = get_game_result()
        if result:
            draw_board([])
            draw_pieces()
            draw_game_result(result)
            pygame.display.flip()
            pygame.time.wait(5000)
            pygame.quit()
            sys.exit()
        return

    if not chess_board.turn:
        _, ai_move = minimax(chess_board, 4, float('-inf'), float('inf'), True, 'Black')
        if ai_move is not None:
            chess_board.push(ai_move)
            result = get_game_result()
            if result:
                draw_board([])
                draw_pieces()
                draw_game_result(result)
                pygame.display.flip()
                pygame.time.wait(5000)
                pygame.quit()
                sys.exit()

def main():
    global highlight_moves
    highlight_moves = []
    clock = pygame.time.Clock()
    selected_square = None

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                x, y = pygame.mouse.get_pos()
                col, row = x // TILE_SIZE, 7 - (y // TILE_SIZE)
                square = chess.square(col, row)

                if selected_square is None and chess_board.piece_at(square) and chess_board.color_at(square) == chess_board.turn:
                    selected_square = square
                    moves = list(chess_board.legal_moves)
                    highlight_moves = [(chess.square_file(m.to_square), 7 - chess.square_rank(m.to_square)) for m in moves if m.from_square == square]
                elif selected_square is not None:
                    piece = chess_board.piece_at(selected_square)
                    from_sq = selected_square
                    to_sq = square
                    selected_square = None
                    highlight_moves = []

                    if piece is None:
                        continue

                    is_pawn = piece.piece_type == chess.PAWN
                    target_rank = chess.square_rank(to_sq)
                    promotion_rank = 7 if piece.color == chess.WHITE else 0
                    legal_moves = list(chess_board.legal_moves)

                    if is_pawn and target_rank == promotion_rank:
                        legal_promo_move = None
                        for promo_piece in [chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT]:
                            test_move = chess.Move(from_sq, to_sq, promotion=promo_piece)
                            if test_move in legal_moves:
                                legal_promo_move = test_move
                                break

                        if legal_promo_move:
                            chosen_piece = promotion_menu()
                            final_move = chess.Move(from_sq, to_sq, promotion=chosen_piece)
                            if final_move in legal_moves:
                                chess_board.push(final_move)
                                make_ai_move()
                    else:
                        normal_move = chess.Move(from_sq, to_sq)
                        if normal_move in legal_moves:
                            chess_board.push(normal_move)
                            make_ai_move()

        draw_board(highlight_moves)
        draw_pieces()
        pygame.display.flip()
        clock.tick(60)

def run_ai_vs_ai_game():
    global highlight_moves
    highlight_moves = []
    clock = pygame.time.Clock()
    move_count = 0
    last_positions = []

    while not chess_board.is_game_over() and move_count < 200:
        draw_board(highlight_moves)
        draw_pieces()
        pygame.display.flip()
        pygame.time.wait(500)

        current_fen = chess_board.fen().split(' ')[0]
        current_color = 'White' if chess_board.turn == chess.WHITE else 'Black'
        depth = 3 if chess_board.turn == chess.WHITE else 4

        _, move = minimax(chess_board, depth, float('-inf'), float('inf'), True, current_color)
        if move:
            chess_board.push(move)
            move_count += 1
            last_positions.append(current_fen)
            if last_positions.count(current_fen) >= 3:
                print("Detected repeated position - forcing game end")
                break
            if len(last_positions) > 10:
                last_positions.pop(0)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

    draw_board([])
    draw_pieces()
    result = get_game_result()
    if not result:
        result = "Game terminated after 200 moves"
    draw_game_result(result)
    pygame.display.flip()
    pygame.time.wait(5000)

if __name__ == "__main__":
    menu = pygame_menu.Menu('Chess Game Menu', 400, 300, theme=pygame_menu.themes.THEME_DARK)
    menu.add.button('Play vs AI', main)
    menu.add.button('AI vs AI', run_ai_vs_ai_game)
    menu.add.button('Quit', pygame_menu.events.EXIT)
    menu.mainloop(screen)
