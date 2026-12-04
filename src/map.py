from entity import Player, Enemy

test_map = [[0 for _ in range(20)] for _ in range(20)]
test_map[5][5] = 1
test_map[5][6] = 1
test_map[6][5] = 1
test_map[12][14] = 1

def djikstra(map: list[list[int]], player: Player, enemies: list[Enemy]):
    djikstra_map = [[float('inf') for _ in range(len(map[0]))] for _ in range(len(map))]
    for y in range(0, len(map)):
        for x in range(0, len(map[0])):
            if map[y][x]==1:
                djikstra_map[y][x]="x"
    for enemy in enemies:
        djikstra_map[enemy.position[1]][enemy.position[0]]="x"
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

