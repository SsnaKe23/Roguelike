import json
from random import randint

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
    def __init__(self, hp: int, name: str, speed: int, x: int, y: int, weapon:Weapon=Weapon("fist", 1)) -> None:
        self.hp = hp
        self.name = name
        self.position=[x,y]
        self.weapon = weapon
        self.equipment = []
        self.level=1
        self.alive=True
        self.speed = speed
        self.speed_left=self.speed
        self.attacked=False

    def move(self, x: int, y: int, map: list[list[int]], enemies) ->bool:
        if self.position[1]+y>=0 and self.position[1]+y<len(map) and self.position[0]+x>=0 and self.position[0]+x<len(map[0]):
            for enemy in enemies:
                if enemy.position[0]==self.position[0]+x and enemy.position[1]==self.position[1]+y:
                    if self.attacked == False:
                        com=(f"Bijesz {enemy.name} za {self.weapon.damage} punktów obrażeń!")
                        enemy.take_damage(self.weapon.damage)
                        if enemy.hp<=0:
                            com=(f"Pokonujesz {enemy.name}!")
                            enemies.remove(enemy)
                        self.attacked=True
                        return True, com
                    else:
                        return False, "już zaatakowałeś w tej rundzie!"
            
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
    def __init__(self, hp: int, name: str, speed: int, vision:int, x: int, y: int, weapon:Weapon=Weapon("fist", 1)) -> None:
        self.hp = hp
        self.name = name
        self.position=[x,y]
        self.weapon = weapon
        self.speed = speed
        self.vision = vision
        self.random_destination = ["r","l","u","d"][randint(0,3)]
        self.random_step_counter = 0
    def take_damage(self, number: int):
        self.hp-=number

    def move(self, map: list[list[int]], player: Player, enemies) -> str:
        comm = ""
        x=self.position[0]
        y=self.position[1]
        opcje = []

        for enemy in enemies:
            map[enemy.position[1]][enemy.position[0]]="x"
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
        elif minimum <= self.vision:
            if map[y][x-1] == minimum:
                self.position = [x-1, y]
            elif map[y][x+1] == minimum:
                self.position = [x+1, y]
            elif map[y-1][x] == minimum:
                self.position = [x, y-1]
            elif map[y+1][x] == minimum:
                self.position = [x, y+1]
        else:
            if self.random_destination=="l" and map[y][x-1]!="x":
                self.random_step_counter+=1
                self.position = [x-1, y]
            elif self.random_destination=="r" and map[y][x+1]!="x":
                self.random_step_counter+=1
                self.position = [x+1, y]
            elif self.random_destination=="u" and map[y-1][x]!="x":
                self.random_step_counter+=1
                self.position = [x, y-1]
            elif self.random_destination=="d" and map[y+1][x]!="x":
                self.random_step_counter+=1
                self.position = [x, y+1]
            else:
                self.random_destination = ["r","l","u","d"][randint(0,3)]
            if self.random_step_counter>=3:
                self.random_destination = ["r","l","u","d"][randint(0,3)]
                self.random_step_counter=0
        return comm


def make_enemy(enemy_id: str, x: int, y:str):
    preset = GAME_DATA["enemies"][enemy_id]
    return Enemy(preset["hp"], preset["name"], preset["speed"], preset["vision"], x, y, make_weapon(preset["weapon"]))

class Ring():
    def __init__(self, name: str, ability)->None:
        self.name = name
        self.ability = ability
