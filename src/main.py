import pygame
import json
import sys
from random import randint
from pathlib import Path
from entity import Player, Enemy, Weapon, make_weapon, make_enemy, choose_enemies
from map import djikstra, map_gen, first_empty, random_chest_location, last_empty

MAP_WIDTH = 30
MAP_HEIGHT = 25
TILE_SIZE = 32

SCREEN_WIDTH = MAP_WIDTH*TILE_SIZE
SCREEN_HEIGHT = MAP_HEIGHT*TILE_SIZE+120
FPS = 60
ENEMY_DELAY = 75

COLOR_BG = (20, 20, 25)        # Ciemne tło
COLOR_FLOOR = (50, 50, 60)     # Podłoga
COLOR_WALL = (100, 100, 115)   # Ściana
COLOR_GRID = (35, 35, 42)      # Linie siatki
COLOR_PLAYER = (70, 200, 120)  # Gracz (zielony)
COLOR_HEART = (255,0,0)        # serce
COLOR_ENEMY = (220, 65, 75)    # KOLOR WROGA
COLOR_CHEST = (101, 67, 33)    # kolor skrzynki
COLOR_STAIRS = (75, 190, 235)  # Wyrazisty błękit / cyjan (schody w dół)

COMM = ""

FLOOR_COUNTER = 0

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Roguelike")
clock = pygame.time.Clock()

pygame.font.init()  # inicjalizacja modułu czcionek
font_ui = pygame.font.SysFont("arial", 20, bold=False)

BASE_DIR = Path(__file__).resolve().parent.parent
TILESET_DIR = BASE_DIR / "data" / "StonecryptFree_v1.0" / "PNG"
with open(TILESET_DIR / "tiles.json", "r", encoding="utf-8") as f:
    data_tiles = json.load(f)

tileset_img = pygame.image.load(TILESET_DIR / "tiles_stone.png").convert_alpha()
props_img = pygame.image.load(TILESET_DIR / "props.png").convert_alpha()

variations=[[0 for _ in range(MAP_WIDTH)]for _ in range(MAP_HEIGHT)]
for row in range(0, MAP_HEIGHT):
    for col in range(0, MAP_WIDTH):
        variations[row][col]=randint(0,3)

def spawn_chest(map: list[list[int]], enemies:list[Enemy], player:Player, number:int):
    for _ in range(number):
        new = random_chest_location(map, enemies, player)
        if new not in chests:
            chests.append(new)

def spawn_enemy(map:list[list[int]],name, where:int = 15):
    x = randint(1,len(map[0])-1)
    y = randint(1,len(map)-1)
    while map[y][x]=="x" or map[y][x]<where:
        x = randint(1,len(map[0])-1)
        y = randint(1,len(map)-1)
    enemies.append(make_enemy(name, x, y))

def new_flor():
    global FLOOR_COUNTER
    global map
    global player
    global enemies
    global enemies_queue
    global last_enemy_move_time
    global chests
    global stairs
    FLOOR_COUNTER+=1

    map = map_gen(MAP_WIDTH, MAP_HEIGHT)
    empty_x, empty_y = (first_empty(map))
    player.position=[empty_x,empty_y]

    enemies = []
    enemies_queue = []
    last_enemy_move_time = 0

    chests = []
    stairs = last_empty(map)
    chests_number = FLOOR_COUNTER//10+1
    if chests_number>3: chests_number=3
    spawn_chest(map, enemies, player, chests_number)

    djikstra_map = djikstra(map, player,chests,stairs)
    list_to_spawn = choose_enemies(FLOOR_COUNTER*25)
    for enemy in list_to_spawn:
        spawn_enemy(djikstra_map, enemy)


player = Player(20, "Snake", 6, 0, 0,15,15,14,11,16,13, make_weapon("glewia"))

player.level=1

new_flor()

surr_to_wall_index = {}

for idx, w in enumerate(data_tiles["walls"]):
    if w.get("alt"):
        continue

    key = (
        int(w["NW"]),  # 0: lewy górny
        int(w["N"]),   # 1: górny środkowy
        int(w["NE"]),  # 2: prawy górny
        int(w["W"]),   # 3: lewy
        int(w["E"]),   # 4: prawy
        int(w["SW"]),  # 5: lewy dolny
        int(w["S"]),   # 6: dolny środkowy
        int(w["SE"])   # 7: prawy dolny
    )
    surr_to_wall_index[key] = idx

def get_wall_index(surr: list[int]) ->int:
    nw, n, ne, w, e, sw, s, se = surr

    if nw and n and w:
        nw = 1
    else:
        nw = 0

    if ne and n and e:
        ne = 1
    else:
        ne = 0

    if sw and s and w:
        sw = 1
    else:
        sw = 0

    if se and s and e:
        se = 1
    else:
        se = 0

    key = (nw, n, ne, w, e, sw, s, se)
    return surr_to_wall_index.get(key, 46)

def draw_tile(group:str, index:int, x, y):
    tail_info = data_tiles[group][index]
    rect = pygame.Rect(
        tail_info["x"] * 16,
        tail_info["y"] * 16,
        16,
        16
    )

    if group in ["floors", "walls"]:
        img = tileset_img
    elif group == "props":
        img = props_img

    tile = img.subsurface(rect)
    tile = pygame.transform.scale(tile, (32, 32))
    screen.blit(tile, (x, y))  

def draw_game(screen: pygame.Surface, map: list[list[int]], player: Player, enemies:list[Enemy], chests:list[int,int], stairs:tuple[int,int]):
    screen.fill(COLOR_BG)

    basic_tile_size = 16
    SCALE = 2

    #map drawing
    for y in range(MAP_HEIGHT):
        for x in range(MAP_WIDTH):
            rect=pygame.Rect(x*TILE_SIZE, y*TILE_SIZE, TILE_SIZE, TILE_SIZE)

            #floor draving
            if map[y][x]==0:
                draw_tile("floors",variations[y][x],x*TILE_SIZE, y*TILE_SIZE)

            #walls drawing
            elif map[y][x]==1:
                surr = [5 for _ in range(8)] #lewy gorny - > prawy dolny rzędami    #0 ozn puste, 1 - ścianę
                if y==0:
                    for k in [0,1,2]:
                        surr[k]=1
                    surr[6]=map[y+1][x]
                    if x==0:
                        surr[3]=1
                        surr[5]=1

                        surr[4]=map[y][x+1]
                        surr[7]=map[y+1][x+1]
                    elif x==MAP_WIDTH-1:
                        surr[4]=1
                        surr[7]=1

                        surr[3]=map[y][x-1]
                        surr[5]=map[y+1][x-1]
                    else:
                        surr[3]=map[y][x-1]
                        surr[4]=map[y][x+1]
                        surr[5]=map[y+1][x-1]
                        surr[7]=map[y+1][x+1]

                elif y == MAP_HEIGHT-1:              
                    for k in [5,6,7]:
                        surr[k]=1
                    surr[1]=map[y-1][x]
                    if x==0:
                        surr[0]=1
                        surr[3]=1

                        surr[2]=map[y-1][x+1]
                        surr[4]=map[y][x+1]
                    elif x==MAP_WIDTH-1:
                        surr[2]=1
                        surr[4]=1 

                        surr[0]=map[y-1][x-1]
                        surr[3]=map[y][x-1]
                    else:
                        surr[0]=map[y-1][x-1]
                        surr[2]=map[y-1][x+1]
                        surr[3]=map[y][x-1]
                        surr[4]=map[y][x+1]   

                elif x==0:
                    for k in [0,3,5]:
                        surr[k]=1
                    surr[4]=map[y][x+1]
                    surr[1]=map[y-1][x]
                    surr[2]=map[y-1][x+1]
                    surr[6]=map[y+1][x]
                    surr[7]=map[y+1][x+1]

                elif x==MAP_WIDTH-1:
                    for k in [2,4,7]:
                        surr[k]=1
                    surr[0]=map[y-1][x-1]
                    surr[1]=map[y-1][x]
                    surr[3]=map[y][x-1]
                    surr[6]=map[y+1][x]
                    surr[5]=map[y+1][x-1] 

                else:
                    surr[0]=map[y-1][x-1]
                    surr[1]=map[y-1][x]
                    surr[2]=map[y-1][x+1]
                    surr[3]=map[y][x-1]
                    surr[4]=map[y][x+1]
                    surr[5]=map[y+1][x-1]
                    surr[6]=map[y+1][x]
                    surr[7]=map[y+1][x+1]     

                draw_tile("walls",get_wall_index(surr),x*TILE_SIZE, y*TILE_SIZE)

    #enemy draving
    for enemy in enemies:
        rect=pygame.Rect(enemy.position[0]*TILE_SIZE, enemy.position[1]*TILE_SIZE, TILE_SIZE, TILE_SIZE)
        pygame.draw.rect(screen, COLOR_ENEMY, rect)
        pygame.draw.rect(screen, COLOR_GRID, rect, 1)

    #chest drawing
    for chest in chests:
        draw_tile("props",2,chest[0]*TILE_SIZE, chest[1]*TILE_SIZE)

    #stairs drawing
    draw_tile("floors",7,stairs[0]*TILE_SIZE, stairs[1]*TILE_SIZE) 

    #player draving
    player_info = data_tiles["floors"][7]
    rect = pygame.Rect(
        player_info["x"] * basic_tile_size,
        player_info["y"] * basic_tile_size,
        basic_tile_size,
        basic_tile_size
    )

    player_tile = tileset_img.subsurface(rect)
    player_tile = pygame.transform.scale(player_tile, (basic_tile_size * SCALE, basic_tile_size * SCALE))
    screen.blit(player_tile, (player.position[0]*TILE_SIZE, player.position[1]*TILE_SIZE))   
    

def draw_UI(screen: pygame.Surface, player: Player):
    heart_width = 16
    offset = 5
    for i in range(player.hp):
        layer=i//10
        rect=pygame.Rect(SCREEN_WIDTH-heart_width-offset-(heart_width+offset)*i+layer*(10*(heart_width+offset)),MAP_HEIGHT*TILE_SIZE+offset+layer*(heart_width+offset), heart_width, heart_width)
        pygame.draw.rect(screen, COLOR_HEART, rect)
    if player.attacked==False:
        text_attacked = "(A)"
    else:
        text_attacked = ""

    start_left_ui = offset
    start_left_height = MAP_HEIGHT*TILE_SIZE+offset+2*(heart_width+offset)
    draw_tekst(screen, f"Gracz: {player.name} {' '*4} Poziom: {player.level} {' '*4} Broń: {player.weapon.name} - {player.weapon.damage[0]}d{player.weapon.damage[1]} {' '*4} Ruchy: {player.speed_left}/{player.speed} {text_attacked} {' '*4} Piętro: {FLOOR_COUNTER}", offset, MAP_HEIGHT*TILE_SIZE+offset)
    draw_tekst(screen, COMM, offset+300, MAP_HEIGHT*TILE_SIZE+offset+20+16)
    
    draw_tekst(screen, f"STR: {player.ability['str']}", start_left_ui ,start_left_height, font=pygame.font.SysFont('arial', 17, bold=False))
    draw_tekst(screen, f"DEX: {player.ability['dex']}", start_left_ui+70 ,start_left_height, font=pygame.font.SysFont('arial', 17, bold=False))
    draw_tekst(screen, f"CON: {player.ability['con']}", start_left_ui+140 ,start_left_height, font=pygame.font.SysFont('arial', 17, bold=False))

    draw_tekst(screen, f"INT: {player.ability['int']}", start_left_ui ,start_left_height+20, font=pygame.font.SysFont('arial', 17, bold=False))
    draw_tekst(screen, f"WIS: {player.ability['wis']}", start_left_ui+70 ,start_left_height+20, font=pygame.font.SysFont('arial', 17, bold=False))
    draw_tekst(screen, f"CHA: {player.ability['cha']}", start_left_ui+140 ,start_left_height+20, font=pygame.font.SysFont('arial', 17, bold=False))
    
def draw_tekst(screen: pygame.Surface, text: str, x: int, y:int, color=(255,255,255), font=font_ui):
    text_surface = font.render(text, True, color)
    screen.blit(text_surface, (x, y))

def draw_djikstra(screen: pygame.Surface, map: list[list[int]]):
    for y in range(MAP_HEIGHT):
        for x in range(MAP_WIDTH):
            draw_tekst(screen, str(map[y][x]), x*TILE_SIZE, y*TILE_SIZE)

def main():
    global COMM
    global enemies_queue
    running = True
    current_enemy_steps = 0 
    while running:
        current_time = pygame.time.get_ticks()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN and not enemies_queue and player.alive == True:
                act = False

                if event.key in (pygame.K_UP, pygame.K_w):
                    act, COMM = player.move(0, -1, map, enemies, chests, stairs)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    act, COMM = player.move(0, 1, map, enemies, chests, stairs)
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    act, COMM = player.move(-1, 0, map, enemies, chests, stairs)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    act, COMM = player.move(1, 0, map, enemies, chests, stairs)

                if COMM == "Wchodzisz po schodach":
                    new_flor()
                if act:
                    player.speed_left-=1
                    
                if player.speed_left<=0:
                    player.speed_left=player.speed
                    player.attacked=False
                    djikstra_map=djikstra(map, player, chests, stairs)
                    #print(*djikstra_map, sep="\n")
                    enemies[:] = [e for e in enemies if e.hp > 0]
                    enemies_queue=list(enemies)
                    last_enemy_move_time=current_time
        if enemies_queue and (current_time - last_enemy_move_time >= ENEMY_DELAY):
            current_enemy = enemies_queue[0] 
            attacked=False
            comm = current_enemy.move(djikstra_map, player, enemies)
            if comm != "":
                COMM = comm
                attacked = True

            djikstra_map = djikstra(map, player, chests, stairs)
            current_enemy_steps += 1
            last_enemy_move_time = current_time

    
            if attacked or current_enemy_steps >= current_enemy.speed:
                enemies_queue.pop(0)       
                current_enemy_steps = 0 

            if player.hp <= 0:
                COMM = "Umarłeś! Game over!"
                player.alive=False

        draw_game(screen, map, player, enemies, chests, stairs)
        draw_UI(screen, player)
        djikstra_map=djikstra(map, player, chests, stairs)
        #draw_djikstra(screen, djikstra_map)
        pygame.display.flip()

        clock.tick(FPS)

    pygame.quit()
    sys.exit()

main()