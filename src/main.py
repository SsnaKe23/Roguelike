import pygame
import sys
from entity import Player, Enemy
from map import djikstra, map_gen, first_empty

MAP_WIDTH = 30
MAP_HEIGHT = 25
TILE_SIZE = 32

SCREEN_WIDTH = MAP_WIDTH*TILE_SIZE
SCREEN_HEIGHT = MAP_HEIGHT*TILE_SIZE+90
FPS = 60

COLOR_BG = (20, 20, 25)        # Ciemne tło
COLOR_FLOOR = (50, 50, 60)     # Podłoga
COLOR_WALL = (100, 100, 115)   # Ściana
COLOR_GRID = (35, 35, 42)      # Linie siatki
COLOR_PLAYER = (70, 200, 120)  # Gracz (zielony)
COLOR_HEART = (255,0,0)        # serce
COLOR_ENEMY = (220, 65, 75)    # KOLOR WROGA

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Roguelike")
clock = pygame.time.Clock()

pygame.font.init()  # inicjalizacja modułu czcionek
font_ui = pygame.font.SysFont("arial", 20, bold=False)

map = map_gen(MAP_WIDTH, MAP_HEIGHT)
empty_x, empty_y = (first_empty(map))

player = Player(20, "Snake", empty_x, empty_y)
#wrog_01 = Enemy(10, "Szkielet", 5,10)
#wrog_02 = Enemy(10, "Szkielet", 5,11)
enemies = []

def draw_game(screen: pygame.Surface, map: list[list[int]], player: Player, enemies = list[Enemy]):
    screen.fill(COLOR_BG)

    for y in range(MAP_HEIGHT):
        for x in range(MAP_WIDTH):
            rect=pygame.Rect(x*TILE_SIZE, y*TILE_SIZE, TILE_SIZE, TILE_SIZE)

            if map[y][x]==1:
                color = COLOR_WALL
            elif map[y][x]==0:
                color = COLOR_FLOOR
            elif map[y][x]==2:
                color=COLOR_ENEMY

            pygame.draw.rect(screen, color, rect)

            if player.position == [x,y]:
                pygame.draw.rect(screen, COLOR_PLAYER, rect)

            pygame.draw.rect(screen, COLOR_GRID, rect, 1)

    for enemy in enemies:
        rect=pygame.Rect(enemy.position[0]*TILE_SIZE, enemy.position[1]*TILE_SIZE, TILE_SIZE, TILE_SIZE)
        pygame.draw.rect(screen, COLOR_ENEMY, rect)
        pygame.draw.rect(screen, COLOR_GRID, rect, 1)

def draw_UI(screen: pygame.Surface, player: Player):
    heart_width = 16
    offset = 5
    for i in range(player.hp):
        rect=pygame.Rect(SCREEN_WIDTH-heart_width-offset-(heart_width+offset)*i,MAP_HEIGHT*TILE_SIZE+offset, heart_width, heart_width)
        pygame.draw.rect(screen, COLOR_HEART, rect)

def draw_tekst(screen: pygame.Surface, text: str, x: int, y:int, color=(255,255,255), font=font_ui):
    text_surface = font.render(text, True, color)
    screen.blit(text_surface, (x, y))

def draw_djikstra(screen: pygame.Surface, map: list[list[int]]):
    for y in range(MAP_HEIGHT):
        for x in range(MAP_WIDTH):
            draw_tekst(screen, str(map[y][x]), x*TILE_SIZE, y*TILE_SIZE)

def main():
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:

                player_acted = False

                if event.key in (pygame.K_UP, pygame.K_w):
                    player_acted = player.move(0, -1, map, enemies)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    player_acted = player.move(0, 1, map, enemies)
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    player_acted = player.move(-1, 0, map, enemies)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    player_acted = player.move(1, 0, map, enemies)

                if player_acted:
                    djikstra_map=djikstra(map, player, enemies)
                    #print(*djikstra_map, sep="\n")
                    enemies[:] = [e for e in enemies if e.hp > 0]
                    for enemy in enemies:
                        enemy.move(djikstra_map, player)
                        djikstra_map=djikstra(map, player, enemies)
                    


        draw_game(screen, map, player, enemies)
        draw_UI(screen, player)
        djikstra_map=djikstra(map, player, enemies)
        draw_djikstra(screen, djikstra_map)
        pygame.display.flip()

        clock.tick(FPS)

    pygame.quit()
    sys.exit()

main()