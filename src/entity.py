import json
from random import randint

with open("data/entity.json", "r", encoding="utf-8") as data_file:
    GAME_DATA = json.load(data_file)

class Weapon():
    def __init__(self, name: str, damage: str, mod: str) -> None:
        self.name = name
        self.damage = damage.strip().split("d")
        self.damage[0]=int(self.damage[0])
        self.damage[1]=int(self.damage[1])
        self.mod = mod
        

def make_weapon(weapon_id: str)->Weapon:
    preset = GAME_DATA["weapons"][weapon_id]
    return Weapon(preset["name"], preset["damage"], preset["mod"])

weapons_to_pick = []
for weapon in GAME_DATA['weapons']:
    if weapon not in ["ugryzienie", "szpony", "pazury"]:
        max_damage_temp=GAME_DATA['weapons'][weapon]['damage'].split("d")
        max_damage=int(max_damage_temp[0])*int(max_damage_temp[1])
        weapons_to_pick.append((weapon, max_damage))

weapons_to_pick.sort(key=lambda wiersz: wiersz[1])

def pick_a_weapon(chance:int)->str:
    number = randint(0,3+chance)
    if number>=len(weapons_to_pick):
        number=len(weapons_to_pick)-1
    return weapons_to_pick[number][0]

class Player():
    def __init__(self, hp: int, name: str, speed: int, x: int, y: int, str:int, dex:int, con:int, int:int, wis:int, cha:int, weapon:Weapon=Weapon("fist", "1d4", "str")) -> None:
        self.hp = hp
        self.max_hp = hp
        self.name = name
        self.position=[x,y]
        self.weapon = weapon
        self.level=1
        self.xp=0
        self.alive=True
        self.speed = speed
        self.speed_left=self.speed
        self.attacked=False
        self.roll_bonus = 2
        self.perception = 10

        self.ability = {
            "str":str,
            "dex":dex,
            "con":con,
            "int":int,
            "wis":wis,
            "cha":cha
        }
        
        self.ability_mod = {
            "str":(str-10)//2,
            "dex":(dex-10)//2,
            "con":(con-10)//2,
            "int":(int-10)//2,
            "wis":(wis-10)//2,
            "cha":(cha-10)//2
        }

        self.ac = 10+self.ability_mod["dex"]

    XP_THRESHOLDS = {
        1: 0,
        2: 300,
        3: 900,
        4: 2700,
        5: 6500,
        6: 14000,
        7: 23000,
        8: 34000,
        9: 48000,
        10: 64000,
    }

    def load(self):
        with open("data/save.json", "r", encoding="utf-8") as save_file:
            dict_save = json.load(save_file)
            for key in dict_save:
                if key not in ["floor", "weapon"]:
                    setattr(self, key, dict_save[key])

    def add_xp(self, ammount: int):
        self.xp+=ammount
        next_level = self.level+1
        if next_level in self.XP_THRESHOLDS:
            if self.xp >= self.XP_THRESHOLDS[next_level]:
                self.level+=1
                self.max_hp += randint(1,6) + self.ability_mod['con']
                if self.max_hp>50:
                    self.max_hp=50
                self.hp+=randint(1,6)
                if self.hp>self.max_hp:
                    self.hp=self.max_hp
                if self.level in [5,9,13,17]:
                    self.roll_bonus+=1
                # 4,8,12,16,19 powinno dodawać dwa p do wybranych ability
                return f"Awansujesz! Wchodzisz na {self.level} poziom!"
        return ""

    def move(self, x: int, y: int, map: list[list[int]], enemies, chests: list[int,int], stairs:tuple[int, int]) ->bool:
        if self.position[1]+y>=0 and self.position[1]+y<len(map) and self.position[0]+x>=0 and self.position[0]+x<len(map[0]):
            for enemy in enemies:
                if enemy.position[0]==self.position[0]+x and enemy.position[1]==self.position[1]+y:
                    if self.attacked == False:
                        self.attacked=True
                        attack_roll = randint(1,20)+self.ability_mod[self.weapon.mod]+self.roll_bonus
                        print(attack_roll, enemy.ac)
                        if attack_roll>=enemy.ac:
                            this_damage = 0
                            for _ in range(self.weapon.damage[0]):
                                this_damage+=randint(1,self.weapon.damage[1])
                            this_damage+=self.ability_mod[self.weapon.mod]
                            enemy.take_damage(this_damage)
                            com=(f"Bijesz {enemy.name} za {this_damage} punktów obrażeń!")
                            if enemy.hp<=0:
                                com=(f"Pokonujesz {enemy.name}!")
                                enemies.remove(enemy)
                                temp_com = self.add_xp(enemy.pd)
                                if temp_com!="":
                                    com = temp_com
                            return True, com
                        else:
                            return True, "Nie udało ci się trafić!"
                    else:
                        return False, "Już zaatakowałeś w tej rundzie!"

            for chest in chests:
                if chest[0]==self.position[0]+x and chest[1]==self.position[1]+y:
                    self.add_xp(5)
                    chests.remove(chest)
                    return False, "Skrzynia:"

            if stairs[0]==self.position[0]+x and stairs[1]==self.position[1]+y:
                self.add_xp(5)
                return True, "Wchodzisz po schodach"
            
            if map[self.position[1]+y][self.position[0]+x]==0:
                self.position[0]+=x
                self.position[1]+=y
                return True, ""
            print("ruch nielegalny")
            return True, ""
        else: 
            print("ruch nielegalny")
            return True, ""

    def take_damage(self, number: int, source:str):
        self.hp-=number
        return f"Otrzymales {number} obrażeń od {source}"

class Enemy():
    def __init__(self, hp: int, name: str, speed: int, vision:int, x: int, y: int, str:int, dex:int, con:int, int:int, wis:int, cha:int, ac:int, pd:int, weapon:Weapon=Weapon("fist", "1d4", "str")) -> None:
        self.hp = hp
        self.name = name
        self.position=[x,y]
        self.weapon = weapon
        self.speed = speed
        self.vision = vision
        self.random_destination = ["r","l","u","d"][randint(0,3)]
        self.random_step_counter = 0
        self.ac = ac
        self.pd = pd

        self.ability = {
            "str":str,
            "dex":dex,
            "con":con,
            "int":int,
            "wis":wis,
            "cha":cha
        }

        self.ability_mod = {
            "str":(str-10)//2,
            "dex":(dex-10)//2,
            "con":(con-10)//2,
            "int":(int-10)//2,
            "wis":(wis-10)//2,
            "cha":(cha-10)//2
        }
        
    def take_damage(self, number: int):
        self.hp-=number

    def move(self, map: list[list[int]], player: Player, enemies, chests:list[int, int], stairs:tuple[int,int]) -> str:
        comm = ""
        x=self.position[0]
        y=self.position[1]
        opcje = []

        for enemy in enemies:
            map[enemy.position[1]][enemy.position[0]]="x"

        for chest in chests:
            map[chest[1]][chest[0]]="x"

        map[stairs[1]][stairs[0]]="x"
        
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
            if randint(1,20)+self.ability_mod[self.weapon.mod]>=player.ac:
                this_damage=0
                for _ in range(self.weapon.damage[0]):
                    this_damage+=randint(1,self.weapon.damage[1])
                this_damage+=self.ability_mod[self.weapon.mod]
                comm = player.take_damage(this_damage, self.name)
            else:
                comm = f"{self.name} nie trafia!"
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
    return Enemy(preset["hp"], preset["name"], preset["speed"], preset["vision"], x, y, preset["str"],preset["dex"],preset["con"],preset["int"],preset["wis"],preset["cha"],preset["ac"],preset["pd"],make_weapon(preset["weapon"]))


enemies_pd = []
for enemy in GAME_DATA['enemies']:
    enemies_pd.append((enemy, GAME_DATA['enemies'][enemy]['pd']))

for _ in range(len(enemies_pd)-1):
    for i in range(0, len(enemies_pd)-1):
        if enemies_pd[i][1]<enemies_pd[i+1][1]:
            enemies_pd[i],enemies_pd[i+1]=enemies_pd[i+1],enemies_pd[i]

def choose_enemies(level_pd):
    enemies = []
    options = []
    while level_pd>0:
        options = []
        for enemy in enemies_pd:
            if enemy[1]<level_pd:
                options.append(enemy)
        if options != []:
            choosed = options[randint(0, len(options)-1)]
            enemies.append(choosed[0])
            level_pd-=choosed[1]
        else: break
    return enemies