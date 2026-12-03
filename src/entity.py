class Player():
    def __init__(self, hp: int, name: str, x: int, y: int) -> None:
        self.hp = hp
        self.name = name
        self.position=[x,y]
        self.weapon = None
        self.equipment = []

    def move(self, x: int, y: int, map: list[list[int]], enemies) ->bool:
        if self.position[1]+y>=0 and self.position[1]+y<len(map) and self.position[0]+x>=0 and self.position[0]+x<len(map[0]):
            for enemy in enemies:
                if enemy.position[0]==self.position[0]+x and enemy.position[1]==self.position[1]+y:
                    print(f"Bijesz {enemy.name} za {5} punktów obrażeń!")
                    enemy.take_damage(5)
                    if enemy.hp<=0:
                        print(f"Pokonujesz {enemy.name}!")
                        enemies.remove(enemy)
                    return True
            
            if map[self.position[1]+y][self.position[0]+x]==0:
                self.position[0]+=x
                self.position[1]+=y
                return True
            print("ruch nielegalny")
            return False
        else: 
            print("ruch nielegalny")
            return False

    def take_damage(self, number: int):
        print(f"Otrzymales {number} obrażeń")
        if self.hp-number<=10:
            self.hp-=number

class Enemy():
    def __init__(self, hp: int, name: str, x: int, y: int) -> None:
        self.hp = hp
        self.name = name
        self.position=[x,y]
        self.weapon = None
    def take_damage(self, number: int):
        self.hp-=number

class Weapon():
    def __init__(self, name: str, damage: int) -> None:
        self.name = name
        self.damage = damage

class Ring():
    def __init__(self, name: str, ability)->None:
        self.name = name
        self.ability = ability