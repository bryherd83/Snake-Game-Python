"""
display.py
Opens the game window, draws the board, and turns keys and timer ticks
into GameBoard calls. Game rules live in game_board.py, not here.
"""

import pygame

TILE = 24 # One grid cell = TILE Pixels on Screen
FPS = 60  # Max frames per second; stops the loop from using 100% CPU
MOVE_DELAY = 160  # ms between snake steps (same as baseSpeed in Display.java)
# Custom event the timer sends each time the snake should take a step
MOVE_EVENT = pygame.USEREVENT + 1

# Drawing offsets in pixels, measured from a tile's top-left corner
GLOW_PAD = 3      # how far the food glow sticks out past its tile
FOOD_INSET = 3    # gap between the tile edge and the apple
SHINE_OFFSET = 8  # where the shine dot sits on the apple
HEAD_INSET = 1    # gap around the head square
BODY_INSET = 2    # gap around each body square
EYE_EDGE = 6      # how far the eyes sit from the front of the head
EYE_NEAR = 7      # first eye, measured along the side of the head
EYE_FAR = 15      # second eye, measured along the side of the head

# Key -> (row step, col step). WASD and arrow keys, same as Display.java
DIRECTION_KEYS = {
    pygame.K_w: (-1, 0), pygame.K_UP: (-1, 0),
    pygame.K_s: (1, 0), pygame.K_DOWN: (1, 0),
    pygame.K_a: (0, -1), pygame.K_LEFT: (0, -1),
    pygame.K_d: (0, 1), pygame.K_RIGHT: (0, 1),
}

#Colors (same values as java)
C_BG = (13, 17, 13)
C_GRID = (22, 30, 22)
C_HEAD = (0, 255, 80)
C_FOOD = (255, 55, 55)
C_FOOD_SHINE = (255, 180, 180)
C_FOOD_GLOW = (255, 55, 55, 40)  # last number is alpha (see-through)
C_STEM = (90, 55, 15)
C_OUTLINE = (0, 70, 15)
C_EYE = (5, 5, 5)

class Display:
    """The game window. Draws the board and passes input to the GameBoard.

    All fields start with an underscore: they are private to Display.
    Python does not enforce this; the underscore is a convention that
    tells other classes not to touch these fields.
    """

    def __init__(self, board):
        """
        Opens a window sized to fit the board.
        board: the GameBoard to draw and control, built in main.py and passed
        in (dependency injection), so Display never creates game objects.
        """
        pygame.init()
        # Display has a GameBoard; the board has the snake and food
        self._board = board
        self._width = self._board.cols * TILE
        self._height = self._board.rows * TILE
        self._screen = pygame.display.set_mode((self._width, self._height))
        pygame.display.set_caption("Snake")
        # Clock limits how fast the game loop repeats
        self._clock = pygame.time.Clock()
        # Food glow: a see-through square, built once and reused every frame
        self._food_glow = pygame.Surface((TILE + 2 * GLOW_PAD, TILE + 2 * GLOW_PAD),
                                         pygame.SRCALPHA)
        pygame.draw.rect(self._food_glow, C_FOOD_GLOW, self._food_glow.get_rect(),
                         border_radius=6)

        # Like the Swing Timer in Java: pygame posts MOVE_EVENT every MOVE_DELAY ms
        pygame.time.set_timer(MOVE_EVENT, MOVE_DELAY)

    def run(self):
        """Runs the game loop."""
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == MOVE_EVENT:
                    self._board.step()
                    if self._board.game_over:
                        # Interval 0 turns the timer off
                        pygame.time.set_timer(MOVE_EVENT, 0)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        running = False
                    elif event.key in DIRECTION_KEYS:
                        self._board.steer(*DIRECTION_KEYS[event.key])

            self._screen.fill(C_BG)
            self._draw_grid()
            self._draw_food()
            self._draw_snake()
            pygame.display.flip()
            # Wait so the loop runs at most FPS times per second
            self._clock.tick(FPS)
        pygame.quit()

    def _draw_grid(self):
        """Draws the grid."""
        # Vertical lines, one per column edge
        for c in range(self._board.cols + 1):
            x = c * TILE
            pygame.draw.line(self._screen, C_GRID, (x, 0), (x, self._height))
        # Horizontal lines, one per row edge
        for r in range(self._board.rows + 1):
            y = r * TILE
            pygame.draw.line(self._screen, C_GRID, (0, y), (self._width, y))

    def _draw_food(self):
        """Draws the food as a small apple with a glow, shine, and stem."""
        position = self._board.food_position
        # No food yet (no empty cell was found): nothing to draw
        if position is None:
            return
        row, col = position
        x = col * TILE
        y = row * TILE
        self._screen.blit(self._food_glow, (x - GLOW_PAD, y - GLOW_PAD))
        # Apple body, shine dot, and stem
        pygame.draw.rect(self._screen, C_FOOD, (x + FOOD_INSET, y + FOOD_INSET,
                                              TILE - 2 * FOOD_INSET, TILE - 2 * FOOD_INSET),
                         border_radius=4)
        pygame.draw.circle(self._screen, C_FOOD_SHINE, (x + SHINE_OFFSET, y + SHINE_OFFSET), 2)
        pygame.draw.line(self._screen, C_STEM, (x + TILE // 2, y + FOOD_INSET),
                         (x + TILE // 2 + 2, y), 2)

    def _draw_snake(self):
        """Draws the snake as rounded squares that fade toward the tail."""
        body = self._board.snake_body
        # Draw tail first so the head ends up on top
        for i in range(len(body) - 1, -1, -1):
            row, col = body[i]
            x = col * TILE
            y = row * TILE
            if i == 0:
                pygame.draw.rect(self._screen, C_HEAD, (x + HEAD_INSET, y + HEAD_INSET,
                                              TILE - 2 * HEAD_INSET, TILE - 2 * HEAD_INSET),
                                 border_radius=4)
                self._draw_eyes(x, y)
            else:
                # t goes from near 0 (neck) to near 1 (tail); same fade as Java
                t = i / len(body)
                color = (0, max(int(200 * (1 - t * 0.65)), 50),
                         max(int(25 * (1 - t)), 10))
                rect = (x + BODY_INSET, y + BODY_INSET,
                        TILE - 2 * BODY_INSET, TILE - 2 * BODY_INSET)
                pygame.draw.rect(self._screen, color, rect, border_radius=3)
                # width=1 draws only the outline
                pygame.draw.rect(self._screen, C_OUTLINE, rect, width=1, border_radius=3)

    def _draw_eyes(self, x, y):
        """Draws two eyes on the head, facing the way the snake is moving."""
        d_row, d_col = self._board.snake_direction
        if d_col > 0:       # right
            eyes = [(x + TILE - EYE_EDGE, y + EYE_NEAR), (x + TILE - EYE_EDGE, y + EYE_FAR)]
        elif d_col < 0:     # left
            eyes = [(x + EYE_EDGE, y + EYE_NEAR), (x + EYE_EDGE, y + EYE_FAR)]
        elif d_row > 0:     # down
            eyes = [(x + EYE_NEAR, y + TILE - EYE_EDGE), (x + EYE_FAR, y + TILE - EYE_EDGE)]
        else:               # up
            eyes = [(x + EYE_NEAR, y + EYE_EDGE), (x + EYE_FAR, y + EYE_EDGE)]
        for center in eyes:
            pygame.draw.circle(self._screen, C_EYE, center, 2)
