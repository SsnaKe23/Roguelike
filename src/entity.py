import json

with open("data/entity.json", "r", encoding="utf-8") as data_file:
    GAME_DATA = json.load(data_file)

class Weapon():
    def __init__(self, name: str, damage: int) -> None:
        self.name = name
        self.damage = damage

def make_weapon(weapon_id: str):
    preset = GAME_DATA["weapons"][weapon_id]
    return Weapon(preset["name"], preset["damage"])

class Player():
    def __init__(self, hp: int, name: str, x: int, y: int, weapon:Weapon=Weapon("fist", 1)) -> None:
        self.hp = hp
        self.name = name
        self.position=[x,y]
        self.weapon = weapon
        self.equipment = []
        self.level=1
        self.alive=True

    def move(self, x: int, y: int, map: list[list[int]], enemies) ->bool:
        if self.position[1]+y>=0 and self.position[1]+y<len(map) and self.position[0]+x>=0 and self.position[0]+x<len(map[0]):
            for enemy in enemies:
                if enemy.position[0]==self.position[0]+x and enemy.position[1]==self.position[1]+y:
                    com=(f"Bijesz {enemy.name} za {self.weapon.damage} punktów obrażeń!")
                    enemy.take_damage(self.weapon.damage)
                    if enemy.hp<=0:
                        com=(f"Pokonujesz {enemy.name}!")
                        enemies.remove(enemy)
                    return True, com
            
            if map[self.position[1]+y][self.position[0]+x]==0:
                self.position[0]+=x
                self.position[1]+=y
                return True, ""
            print("ruch nielegalny")
            return True, ""
        else: 
            print("ruch nielegalny")
            return True, ""

    def take_damage(self, number: int):
        self.hp-=number
        return f"Otrzymales {number} obrażeń"

class Enemy():
    def __init__(self, hp: int, name: str, x: int, y: int, weapon:Weapon=Weapon("fist", 1)) -> None:
        self.hp = hp
        self.name = name
        self.position=[x,y]
        self.weapon = weapon
    def take_damage(self, number: int):
        self.hp-=number

    def move(self, map: list[list[int]], player: Player) -> str:
        comm = ""
        x=self.position[0]
        y=self.position[1]
        opcje = []
        if x>0:
            opcje.append(map[y][x-1])
        if x<len(map[0])-1:
            opcje.append(map[y][x+1])
        if y>0:
            opcje.append(map[y-1][x])
        if y<len(map)-1:
            opcje.append(map[y+1][x])
        for i in range(0, len(opcje)):
            if opcje[i]=="x":
                opcje[i]=float('inf')

        minimum = min(opcje)
        if minimum == 0:
            comm = player.take_damage(self.weapon.damage)
        elif map[y][x-1] == minimum:
            self.position = [x-1, y]
        elif map[y][x+1] == minimum:
            self.position = [x+1, y]
        elif map[y-1][x] == minimum:
            self.position = [x, y-1]
        else:
            self.position = [x, y+1]
        return comm


def make_enemy(enemy_id: str, x: int, y:str):
    preset = GAME_DATA["enemies"][enemy_id]
    return Enemy(preset["hp"], preset["name"], x, y, make_weapon(preset["weapon"]))

class Ring():
    def __init__(self, name: str, ability)->None:
        self.name = name
        self.ability = ability
