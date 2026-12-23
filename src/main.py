import pygame
import json
import sys
import os
from random import randint
from pathlib import Path
from entity import Player, Enemy, Weapon, make_weapon, make_enemy, choose_enemies, pick_a_weapon
from map import djikstra, map_gen, first_empty, random_chest_location, last_empty, make_map_index_to_draw
from saving import save

FOGG = True

MAP_WIDTH = 30
MAP_HEIGHT = 25
TILE_SIZE = 32

SCREEN_WIDTH = MAP_WIDTH*TILE_SIZE
SCREEN_HEIGHT = MAP_HEIGHT*TILE_SIZE+120
FPS = 60
ENEMY_DELAY = 75

COLOR_BG = (20, 20, 25)
COLOR_FOG_UNEXPLORED = (12, 12, 16)
COLOR_FOG_EXPLORED = (15, 15, 22, 165)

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
map_index_to_draw = []

def spawn_chest(map: list[list[int]], enemies:list[Enemy], player:Player, number:int, stairs:list[int, int]):
    for _ in range(number):
        new = random_chest_location(map, enemies, player, stairs)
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
    global map_index_to_draw
    global visited
    FLOOR_COUNTER+=1

    visited=[[0 for _ in range(MAP_WIDTH)] for _ in range(MAP_HEIGHT)]

    map = map_gen(MAP_WIDTH, MAP_HEIGHT)
    empty_x, empty_y = (first_empty(map))
    player.position=[empty_x,empty_y]
    stairs = last_empty(map)

    enemies = []
    enemies_queue = []
    last_enemy_move_time = 0

    chests = []

    djikstra_map = djikstra(map, player,chests,stairs)
    list_to_spawn = choose_enemies(FLOOR_COUNTER*25)
    for enemy in list_to_spawn:
        spawn_enemy(djikstra_map, enemy)

    chests_number = FLOOR_COUNTER//10+1
    if chests_number>3: chests_number=3
    spawn_chest(map, enemies, player, chests_number, stairs)

    map_index_to_draw = make_map_index_to_draw(map, MAP_HEIGHT, MAP_WIDTH)


player = Player(20, "Snake", 6, 0, 0,15,15,14,11,16,13, make_weapon(pick_a_weapon(FLOOR_COUNTER)))

player.level=1

new_flor()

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

def draw_game(screen: pygame.Surface, player: Player, enemies:list[Enemy], chests:list[int,int], stairs:tuple[int,int], djikstra_map:list[list[int]]):
    screen.fill(COLOR_BG)

    #map drawing
    for y in range(MAP_HEIGHT):
        for x in range(MAP_WIDTH):
            draw_tile(map_index_to_draw[y][x][0],map_index_to_draw[y][x][1],x*TILE_SIZE, y*TILE_SIZE)

    #enemy draving
    for enemy in enemies:
        if FOGG==True:
            if djikstra_map[enemy.position[1]][enemy.position[0]]<=player.perception:
                enemy_token_path = os.path.join(BASE_DIR, "data", "tokens", f"{enemy.name}.png")
                enemy_img = pygame.image.load(enemy_token_path).convert_alpha()
                screen.blit(enemy_img, (enemy.position[0] * TILE_SIZE, enemy.position[1] * TILE_SIZE))
        else:
            enemy_token_path = os.path.join(BASE_DIR, "data", "tokens", f"{enemy.name}.png")
            enemy_img = pygame.image.load(enemy_token_path).convert_alpha()
            screen.blit(enemy_img, (enemy.position[0] * TILE_SIZE, enemy.position[1] * TILE_SIZE))

    #chest drawing
    for chest in chests:
        draw_tile("props",2,chest[0]*TILE_SIZE, chest[1]*TILE_SIZE)

    #stairs drawing
    draw_tile("floors",7,stairs[0]*TILE_SIZE, stairs[1]*TILE_SIZE) 

    player_token_path = os.path.join(BASE_DIR, "data", "tokens", "player.png")
    player_img = pygame.image.load(player_token_path).convert_alpha()
    screen.blit(player_img, (player.position[0] * TILE_SIZE, player.position[1] * TILE_SIZE))
    

def draw_UI(screen: pygame.Surface, player: Player):
    heart_width = 16
    offset = 5
    path = os.path.join(BASE_DIR, "data", "tokens", "heart.png")
    img = pygame.image.load(path).convert_alpha()
    
    for i in range(player.hp):
        layer=i//10
        screen.blit(img, (SCREEN_WIDTH-heart_width-offset-(heart_width+offset)*i+layer*(10*(heart_width+offset)),MAP_HEIGHT*TILE_SIZE+offset+layer*(heart_width+offset)))
    if player.attacked==False:
        text_attacked = "(A)"
    else:
        text_attacked = ""
    

    start_left_ui = offset
    start_left_height = MAP_HEIGHT*TILE_SIZE+offset+2*(heart_width+offset)
    draw_tekst(screen, f"Gracz: {player.name} {' '*4} Poziom: {player.level} {' '*4} Broń: {player.weapon.name} - {player.weapon.damage[0]}d{player.weapon.damage[1]} {' '*4} Ruchy: {player.speed_left}/{player.speed} {text_attacked} {' '*4} Piętro: {FLOOR_COUNTER}", offset, MAP_HEIGHT*TILE_SIZE+offset)
    COMM_lines=COMM.split("\n")
    line_counter=0
    for line in COMM_lines:
        draw_tekst(screen, line, offset+300, MAP_HEIGHT*TILE_SIZE+offset+20+16+20*line_counter)
        line_counter+=1
    
    draw_tekst(screen, f"STR: {player.ability['str']}", start_left_ui ,start_left_height, font=pygame.font.SysFont('arial', 17, bold=False))
    draw_tekst(screen, f"DEX: {player.ability['dex']}", start_left_ui+70 ,start_left_height, font=pygame.font.SysFont('arial', 17, bold=False))
    draw_tekst(screen, f"CON: {player.ability['con']}", start_left_ui+140 ,start_left_height, font=pygame.font.SysFont('arial', 17, bold=False))

    draw_tekst(screen, f"INT: {player.ability['int']}", start_left_ui ,start_left_height+20, font=pygame.font.SysFont('arial', 17, bold=False))
    draw_tekst(screen, f"WIS: {player.ability['wis']}", start_left_ui+70 ,start_left_height+20, font=pygame.font.SysFont('arial', 17, bold=False))
    draw_tekst(screen, f"CHA: {player.ability['cha']}", start_left_ui+140 ,start_left_height+20, font=pygame.font.SysFont('arial', 17, bold=False))

def draw_fogg(djikstra_map:list[int,int], visited:list[list[int]], player:Player):
    radius=player.perception
    for y in range(MAP_HEIGHT):
        for x in range(MAP_WIDTH):
            if djikstra_map[y][x]!="x":
                if djikstra_map[y][x]<=radius:
                    if visited[y][x]==0:
                        visited[y][x]=1
                elif djikstra_map[y][x]>radius and visited[y][x]==1:
                    fog_explored_tile = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
                    fog_explored_tile.fill((15, 15, 22, 130))
                    screen.blit(fog_explored_tile, (x*TILE_SIZE, y*TILE_SIZE))
                else:
                    fog_unexplored_tile = pygame.Surface((TILE_SIZE, TILE_SIZE))
                    fog_unexplored_tile.fill((12, 12, 16))
                    screen.blit(fog_unexplored_tile, (x*TILE_SIZE, y*TILE_SIZE))
            else:
                fog_unexplored_tile = pygame.Surface((TILE_SIZE, TILE_SIZE))
                fog_unexplored_tile.fill((12, 12, 16))
                screen.blit(fog_unexplored_tile, (x*TILE_SIZE, y*TILE_SIZE))
    
    
def draw_tekst(screen: pygame.Surface, text: str, x: int, y:int, color=(255,255,255), font=font_ui):
    text_surface = font.render(text, True, color)
    screen.blit(text_surface, (x, y))

def draw_djikstra(screen: pygame.Surface, map: list[list[int]]):
    for y in range(MAP_HEIGHT):
        for x in range(MAP_WIDTH):
            draw_tekst(screen, str(map[y][x]), x*TILE_SIZE, y*TILE_SIZE)

def main():
    global COMM
    global FLOOR_COUNTER
    global enemies_queue
    running = True
    current_enemy_steps = 0 
    djikstra_map=djikstra(map, player, chests, stairs)
    needs_to_redraw=True
    wait_chest=False
    while running:
        current_time = pygame.time.get_ticks()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN and not enemies_queue and player.alive == True:
                act = False

                if wait_chest==True:
                    if event.key == pygame.K_e:
                        COMM=f"Bierzesz: {picked_weapon.name}"
                        player.weapon=picked_weapon
                        needs_to_redraw=True
                        wait_chest=False
                    elif event.key == pygame.K_q:
                        COMM=f"Porzucasz: {picked_weapon.name}, skrzynia przepada"
                        needs_to_redraw=True
                        wait_chest=False
                else:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        act, COMM = player.move(0, -1, map, enemies, chests, stairs)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        act, COMM = player.move(0, 1, map, enemies, chests, stairs)
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        act, COMM = player.move(-1, 0, map, enemies, chests, stairs)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        act, COMM = player.move(1, 0, map, enemies, chests, stairs)
                    elif event.key == pygame.K_z:
                        save(player, FLOOR_COUNTER)
                        COMM = "Zapisano!"
                        needs_to_redraw=True
                    elif event.key == pygame.K_l:
                        player.load()
                        with open("data/save.json", "r", encoding="utf-8") as save_file:
                            dict_save = json.load(save_file)
                            FLOOR_COUNTER = dict_save["floor"]-1
                        COMM = "Wczytano!"
                        new_flor()
                        djikstra_map=djikstra(map, player, chests, stairs)
                        needs_to_redraw=True

                    if COMM == "Wchodzisz po schodach":
                        new_flor()
                        djikstra_map=djikstra(map, player, chests, stairs)
                        needs_to_redraw=True
                    if COMM == "Skrzynia:":
                        picked_weapon=make_weapon(pick_a_weapon(FLOOR_COUNTER))
                        health_potion=randint(0,1)
                        COMM+=f"\n{picked_weapon.name}    {picked_weapon.damage}    {picked_weapon.mod.upper()}"
                        if health_potion==1:
                            health_ammount=randint(1,6)
                            player.hp+=health_ammount
                            if player.hp>player.max_hp:
                                player.hp=player.max_hp
                            COMM+=f"    |    mikstura leczenia 1d6:   {health_ammount}"
                        COMM+="\n[E] - weź    [Q] - porzuć"
                        djikstra_map=djikstra(map, player, chests, stairs)
                        needs_to_redraw=True
                        wait_chest = True
                    if act:
                        player.speed_left-=1
                        djikstra_map=djikstra(map, player, chests, stairs)
                        needs_to_redraw=True
                        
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
            comm = current_enemy.move(djikstra_map, player, enemies, chests, stairs)
            needs_to_redraw=True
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

        if needs_to_redraw:
            draw_game(screen, player, enemies, chests, stairs, djikstra_map)
            draw_UI(screen, player)
            if FOGG:
                draw_fogg(djikstra_map, visited, player)
            #draw_djikstra(screen, djikstra_map)
            pygame.display.flip()
            needs_to_redraw=False

        clock.tick(FPS)

    pygame.quit()
    sys.exit()

main()