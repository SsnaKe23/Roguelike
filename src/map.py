from entity import Player, Enemy
from random import randint

def map_gen(width:int, height:int)->list[list[int]]:
    empty_sum = 0
    min_w = 4
    min_h = 4
    max_w = 7
    max_h = 7
    map = [[1 for _ in range(width)] for _ in range(height)]
    centers = []

    #generuję top left i bottom right narożnik pokoju
    x1 = randint(1, width-max_w-1)
    y1 = randint(1, height-max_h-1)

    x2 = randint(x1+min_w, width-2)
    y2 = randint(y1+min_h, height-2)

    while x2>x1+max_w:
        x2 = randint(x1+min_w, width-2)

    while y2>y1+max_h:
        y2 = randint(y1+min_h, height-2)

    for x in range(x1,x2+1):
        for y in range(y1, y2+1):
            map[y][x]=0
    centers.append((x1+(x2-x1)//2,y1+(y2-y1)//2))

    for _ in range(200):
        #generuję top left i bottom right narożnik pokoju
        x1 = randint(1, width-min_w-2)
        y1 = randint(1, height-min_h-2)

        x2 = randint(x1+min_w, width-2)
        y2 = randint(y1+min_h, height-2)

        #sprawdzam czy obszar zawiera wyłącznie ściany (obranówki pokoju też)
        all_walls = True
        for x in range(x1-1,x2+2):
            for y in range(y1-1, y2+2):
                if map[y][x]!=1:
                    all_walls=False

        #wypełniam pokój pustką, jeśli poprzednie prawdziwe
        if all_walls:
            for x in range(x1,x2+1):
                for y in range(y1, y2+1):
                    map[y][x]=0
            centers.append((x1+(x2-x1)//2,y1+(y2-y1)//2))

    centers.sort()

    for center in centers:
        map[center[1]][center[0]]=1

    for i in range(0, len(centers)-1):
        x1 = centers[i][0]
        x2 = centers[i+1][0]
        y1 = centers[i][1]
        y2 = centers[i+1][1]

        x_left = min(x1,x2)
        x_right = max(x1,x2)

        if x_left == centers[i][0]:
            y_left = centers[i][1]
        else:
            y_left = centers[i+1][1]

        for x in range(x_left, x_right+1):
            map[y_left][x]=0

        y_up = max(y1, y2)
        y_down = min(y1,y2)

        for y in range(y_down, y_up+1):
            map[y][x_right]=0

    return map

def first_empty(map: list[list[int]])->tuple[int, int]:
    for x in range(1, len(map[0])-1):
        for y in range(1, len(map)-1):
            if map[y][x]==0:
                return(x,y)

def last_empty(map: list[list[int]])->tuple[int,int]:
    for x in range(len(map[0])-1, 0, -1):
        for y in range(len(map)-1, 0, -1):
            if map[y][x]==0:
                return(x,y)

def djikstra(map: list[list[int]], player: Player, chests:list[int,int], stairs:tuple[int,int]):
    djikstra_map = [[float('inf') for _ in range(len(map[0]))] for _ in range(len(map))]
    for y in range(0, len(map)):
        for x in range(0, len(map[0])):
            if map[y][x]==1:
                djikstra_map[y][x]="x"

    for chest in chests:
        djikstra_map[chest[1]][chest[0]]="x"

    djikstra_map[stairs[1]][stairs[0]]="x"
    
    # for enemy in enemies:
    #     djikstra_map[enemy.position[1]][enemy.position[0]]="x"
    djikstra_map[player.position[1]][player.position[0]]=0

    def djikstra_rek(map: list[list[int]], x, y, i=0):
        if x<len(map[0])-1 and map[y][x+1] != "x" and map[y][x+1]>i+1:
            map[y][x+1]=i+1
            djikstra_rek(map, x+1, y, i+1)
        if x>0 and map[y][x-1] != "x" and map[y][x-1]>i+1:
            map[y][x-1]=i+1
            djikstra_rek(map, x-1, y, i+1)
        if y>0 and map[y-1][x] != "x" and map[y-1][x]>i+1:
            map[y-1][x]=i+1
            djikstra_rek(map, x, y-1, i+1)
        if y<len(map)-1 and map[y+1][x] != "x" and map[y+1][x]>i+1:
            map[y+1][x]=i+1
            djikstra_rek(map, x, y+1, i+1)
    djikstra_rek(djikstra_map,player.position[0], player.position[1])
    
    return djikstra_map

def random_chest_location(map: list[list[int]], enemies: list[Enemy], player: Player):
    options = []
    good = [[1,1,1,0,0,0,0,0,0],[0,0,1,0,0,1,0,0,1],[0,0,0,0,0,0,1,1,1],[1,0,0,1,0,0,1,0,0],[1,1,1,1,0,0,1,0,0],[1,1,1,0,0,1,0,0,1], [1,0,0,1,0,0,1,1,1], [0,0,1,0,0,1,1,1,1]]
    for y in range(1, len(map)-1):
        for x in range(1, len(map[0])-1):
            if map[y][x]==0:
                walls = [0 for _ in range(9)]  #lewy górny -> prawy dolny rzędami 
                a=0
                for y_0 in (-1, 0, 1):
                    for x_0 in (-1, 0, 1):
                        if map[y+y_0][x+x_0]==1:
                            walls[a]=1
                        a+=1
                if walls in good:
                    options.append([x,y])
    for enemy in enemies:
        if [enemy.position[0],enemy.position[1]] in options:
            options.remove([enemy.position[0],enemy.position[1]])
    if [player.position[0], player.position[1]] in options:
        options.remove([player.position[0], player.position[1]])
    return options[randint(0, len(options)-1)]

