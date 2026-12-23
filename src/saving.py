from entity import Player, Weapon
import json

player = Player(20, "Snake", 6, 0, 0,15,15,14,11,16,13)

def save(player: Player, floor:int):
    dict_save={}
    dict_save["hp"]=player.hp
    dict_save["max_hp"]=player.max_hp
    dict_save["name"]=player.name
    dict_save["weapon"]=player.weapon.name
    dict_save["lavel"]=player.level
    dict_save["xp"]=player.xp
    dict_save["alive"]=player.alive
    dict_save["speed"]=player.speed
    dict_save["speed_left"]=player.speed_left
    dict_save["attacked"]=player.attacked
    dict_save["roll_bonus"]=player.roll_bonus
    dict_save["perception"]=player.perception
    dict_save["ability"]=player.ability
    dict_save["ability_mod"]=player.ability_mod
    dict_save["ac"]=player.ac
    dict_save["floor"]=floor

    with open("data/save.json", "w", encoding="utf-8") as save_file:
        json.dump(dict_save, save_file, indent=4, ensure_ascii=False)
