# The Bannerlord
import random as r
import time as t
import json as j
import warnings as w

# Text adventure loosely based off of Mount and Blade II: Bannerlord
# Try it, very good game

def error(code="N/A", function="N/A", fatal=False, message="N/A", unusual=False):
    print("")
    print("")
    print("ERROR")
    if not fatal:
        print(f"Error code: {code}")
        print(f"Location: {function}")

    if fatal:
        raise RuntimeError(message)
    
    if unusual:
        #raise RuntimeWarning(message)
        w.warn(message)

    print("")
    print("")
    # Might be revamping to use just general text instead of codes.
    # 0: Debug return for testing
    # 1: Issue with a variable having a string not accepted when expecting one, causing a fail in the function.
    # 2: Variable value has gone into a range not accepted.

global debugging

class Player:

    def __init__(self, name):
        self.name = name
        self.alive = True
        self.max_hp = 50
        self.hp = 50
        self.level = 0
        self.xp = 750
        self.xp_lvl_up = 750
        self.tier = 0
        self.tactics_skill = 0
        self.armour_name = "Rags"
        self.armour_red = 0
        self.money = 0
        self.skill_p = 0
        self.inventory = []
        self.party = []
        self.level_up(hidden=True)

    def get_tier(self):
        self.tier = self.level // 10 + 1

    def level_up(self, hidden=False):
        if self.level < 0:
            error(fatal=True, message="Expected positive level input, got negative")
        if self.skill_p < 0:
            error(unusual=True, message="Expected positive skill points, got negative")
        if not hidden==True:
            print(f"You leveled up! Your level is now {self.level+1}")
        self.level += 1
        self.max_hp += 5
        self.hp = self.max_hp
        self.skill_p += 1
        self.xp -= self.xp_lvl_up
        self.xp_lvl_up += 250
        self.get_tier()

    def check_xp(self):
        while self.xp >= self.xp_lvl_up:
            self.level_up()

    def skill_point_question(self):
        if self.skill_p > 0:
            print("Which skills would you like to increase:\n"
                  "1. tactics_skill: +0.1 battle win multiplier\n"
                  "2. Max hp: +5 to max hp")
            while True:
                choice = input("> ").lower()
                match choice:
                    case "tactics_skill":
                        self.upgrade_skill(choice)
                        break
                    case "1":
                        self.upgrade_skill("tactics_skill")
                        break
                    case "max hp":
                        self.upgrade_skill(choice)
                        break
                    case "2":
                        self.upgrade_skill("max hp")
                        break
                    case "exit":
                        break
                    case _:
                        print("Invalid input")
            if choice != "exit":
                self.skill_p -= 1

        else:
            print("You have no skill points to use.")

    def upgrade_skill(self, skill):
        match skill:
            case "tactics_skill":
                self.tactics_skill += 0.1
            case "max hp":
                self.max_hp += 5
                self.hp += 5
            case _:
                error(fatal=True, message="Fix this skill issue (lol, but in all seriousness previous guard failed)")

    def take_damage(self, damage, attacker, blunt=False):
        if blunt == False:
            final_damage = max(0, round(damage * (1 - self.armour_red / 100)))
        elif blunt == True:
            # the higher the number to the right (x / y, so y) is, the less effective armour reduction is
            final_damage = max(0, round(damage * (1 - self.armour_red / 200)))
        damage_blocked = damage - final_damage
        self.hp -= final_damage

        if damage < 0:
            error(fatal=True, message="Expected damage to be positive, got negative")

        if self.hp < 1:
            print(f"You died by the hands of {attacker}.")
            self.alive = False
        else:
            print(f"{attacker} did {final_damage} against you, your armour blocked {damage_blocked}. Your hp is now {self.hp}.")

    def __str__(self):
        return(f"{self.name}'s statistics:\n"
               f"Level: {self.level}\n"
               f"tactics_skill: {self.tactics_skill}\n"
               f"Max HP: {self.max_hp}\n"
               f"Current HP: {self.hp}\n"
               f"Armour: {self.armour_name}, {self.armour_red}% reduction to damage\n"
               f"Available skill points: {self.skill_p}\n"
               f"Inventory: {', '.join(str(Item) for Item in self.inventory)}\n"
               f"Party: {', '.join(self.party)}")

class Soldier:
    def __init__(self, name, tier):
        self.name = name
        self.tier = tier
        self.get_stats()

    def __str__(self):
        return(f"""
        Name: {self.name}
        Tier: {self.tier}
        HP: {self.hp}
        Damage: {self.damage}
        Armour type: {self.armour}
        Armour reduction percentage: {self.armour_red}
        Mount: {self.mount}
        """)

    def get_stats(self):
        if self.tier == 1:
            self.hp = 75
            self.damage = 10
            self.armour = "Rags"
            self.armour_red = 0
            self.mount = "N/A"
        elif self.tier == 2:
            self.hp = 100
            self.damage = 25
            self.armour = "Gambeson"
            self.armour_red = 15
            self.mount = "N/A"
        elif self.tier == 3:
            self.hp = 125
            self.damage = 40
            self.armour = "Chainmail"
            self.armour_red = 30
            self.mount = "N/A"
        elif self.tier == 4:
            self.hp = 125
            self.damage = 45
            self.armour = "Lamellar"
            self.armour_red = 65
            self.mount = "N/A"
        elif self.tier == 5:
            self.hp = 125
            self.damage = 50
            self.armour = "Plate"
            self.armour_red = 80
            self.mount = "N/A"
        elif self.tier == 6:
            self.hp = 150
            self.damage = 75
            self.armour = "Plate"
            self.armour_red = 80
            self.mount = "Horse"
        else:
            error(fatal=True, message="Troop tier isn't in accepted range")

class Enemy:

    def __init__(self, name, tier, tactic_skill):
        self.name = name
        self.tier = tier
        self.tactic_skill = tactic_skill
        self.party_limit = tier * 25
        self.get_troops()

    def __str__(self):
        return(f"Name: {self.name}\n"
              f"Tier: {self.tier}\n"
              f"Tactics Skill: {self.tactic_skill}\n"
              f"Party Limit: {self.party_limit}\n")
              
    def get_troops(self):
        self.troops = r.randint((self.party_limit - 50), self.party_limit)
        # WiP
        #recruits = (self.troops / )
        #militias = 
        #warriors = 
        #veterans = 
        #man_at_armss = 
        #knights = 


class Item:
    def __init__(self, name, damage, hp_restore, value):
        self.name = name
        self.damage = damage
        self.hp_restore = hp_restore
        self.value = value
        self.check_values()

    def __str__(self):
        return self.name    

    def check_values(self):
        if self.damage < 0:
            error(unusual=True, message="Code 2, self.damage is negative, should be 0 or more")
        if self.hp_restore < 0:
            error(unusual=True, message="Code 2, self.hp_restore is negative, should be 0 or more")
        if self.value < 0:
            # Why tho? Why the hell do you need to pay someone to take something from you? It's legit the other way around.
            error(unusual=True, message="Value of an item is negative, ignore this if that's intentional")

class Town:

    def __init__(self, name="Placeholder", armour_shop=False, weapon_shop=False, misc_shop=False, mount_shop=False, tavern=False, owner="Placeholder", kingdom="Placeholder", available_recruits=0):
        self.name = name
        self.armour_shop = armour_shop
        self.weapon_shop = weapon_shop
        self.misc_shop = misc_shop
        self.mount_shop = mount_shop
        self.tavern = tavern
        self.owner = owner
        self.kingdom = kingdom
        self.available_recruits = available_recruits
        self.shops = {
            "Armour shop": self.armour_shop,
            "Weapon shop": self.weapon_shop,
            "Miscellaneous shop": self.misc_shop,
            "Tavern": self.tavern,
            "Mount shop": self.mount_shop
        }

    def __str__(self):
        return (
            f"You have arrived at {self.name}.\n"
            f"{self.name} is owned by {self.owner} and is part of the {self.kingdom}.\n"
            f"There are {self.available_recruits} available recruits in the town.\n"
            f"\n"
        )
    
    def store(self, type, available_items):
        type = str(type).capitalize()
        print(f"You have arrived at the {type}")
        print("Which of the following items would you like to purchase?")
        # Gonna need a list to pick items from.
        #print("\n".join())

    def options(self):
        while True:
            print(f"You're currently at {self.name}, owned by {self.owner} of the {self.kingdom}.")
            iteration = 0
            shop_list = {}
            for name, exists in self.shops.items():
                if exists:
                    iteration += 1
                    shop_list[iteration] = name
            print("This town has a:" if len(shop_list) == 1 else "This town has:")
            print("\n".join(f"{k}: {v}" for k, v in shop_list.items()))
            print("")
            choice = input("Which would you like to enter? (Type 'recruit' to get recruitment options, exit to exit): ").capitalize()
            if choice.isdigit():
                choice = int(choice)
            else:
                pass

            if choice in shop_list.keys():
                selected_shop = shop_list[choice]
                break
            elif choice in shop_list.values():
                selected_shop = choice
                break
            elif choice == "Recruit":
                self.recruit_town()
            elif choice == "Exit":
                return
            else:
                print("Invalid input, type a number corresponding to the shop you want to enter, or it's name.\n")

        match selected_shop:
            case "Armour shop":
                self.store("Armour shop", r.randint(2, 6))
            case "Weapon shop":
                self.store("Weapon shop", r.randint(2, 6))
            case "Miscellaneous shop":
                self.store("Miscellaneous shop", r.randint(4, 9))
            case "Tavern":
                # The tavern is gonna be a place to recruit companions, or get jobs. Dunno yet, so we'll pass
                print("WIP")
                pass
            case "Mount shop":
                self.store("Mount shop", r.randint(1, 5))
            case _:
                error(fatal=True, message="Expected shop choice, got other instead")

    def recruit_town(self):
        print(f"Available recruits: {self.available_recruits}")
        loop = True
        recruitment_amount = 0
        while loop == True:
            recruitment_amount = input("How many recruits would you like to recruit?: ")
            try:
                recruitment_amount = int(recruitment_amount)
                #pass
            except ValueError:
                    print("Enter an integer (full number, no decimals)")
                    continue
            if recruitment_amount > self.available_recruits:
                print(f"Max number of recruits are {self.available_recruits}")
            elif recruitment_amount < 0:
                print("Type a positive number, or 0")
            else:
                loop = False
        for i in range(recruitment_amount):
            player_hero.party.append("Recruit")
            self.available_recruits -= 1
        print(f"recruited {recruitment_amount} recruits")
        print("")
    

def world_map():
    print(f"You're currently {current_loc}")

def battle(defender, attacker):
    if attacker == player_hero:
        print(f"You're attacking {defender}.")
        print(defender)
    elif defender == player_hero:
        print(f"{attacker} is attacking you!")
        print(attacker)
    else:
        error(fatal=True, message="Defender and attackers are both NPCs")


print("Welcome to")
print(R"""
  ________            ____                              __                   __
 /_  __/ /_  ___     / __ )____ _____  ____  ___  _____/ /   ____  _________/ /
  / / / __ \/ _ \   / __  / __ `/ __ \/ __ \/ _ \/ ___/ /   / __ \/ ___/ __  / 
 / / / / / /  __/  / /_/ / /_/ / / / / / / /  __/ /  / /___/ /_/ / /  / /_/ /  
/_/ /_/ /_/\___/  /_____/\__,_/_/ /_/_/ /_/\___/_/  /_____/\____/_/   \__,_/   
""")
print("""
      

""")

# Initializing classes
#player = Player("Jelly Doe")

recruit = Soldier("Recruit", 1)
militia = Soldier("Militia", 2)
warrior = Soldier("Warrior", 3)
veteran = Soldier("Veteran", 4)
man_at_arms = Soldier("Man-at-Arms", 5)
knight = Soldier("Knight", 6)

# Events

def bandit_attack():
    bandit_1 = Enemy("golbin", player_hero.tier, 5)
    battle(player_hero, bandit_1)

# Main loop

def event_maker():
    pass

def debug():
    global debugging
    debug_town = Town("John's town", True, True, True, True, True, "John Doe", "Kingdom of John", 10)
    debug_enemy = Enemy("Jane Doe", 10, 2)
    #debugging = True
    while debugging == True:
        if player_hero.alive == False:
            debugging = False
            break
        print("")
        print(player_hero.alive)
        print(debugging)
        print(f"Debug commands: \n"
            "1: Player skill point test\n"
            "2: Inventory test\n"
            "3: Error test\n"
            "4: Crash error test\n"
            "5: Unusual error test\n"
            "6: Town test\n"
            "7: Battle test\n"
            "print: Prints information about: town, player\n"
            "give dev weapon: Gives an overpowered weapon\n"
            "give dev consumable: Gives an overpowered consumable\n"
            "take damage: Take damage\n"
            "add party: Adds a dummy to the party\n"
            "armours: Prints all armours and their stats\n"
            "events: Gives a list of events\n"
            "\n"
            "To exit debug mode, type n\n")
        debug_choice = input("Debug choice: ")
        if debug_choice == "1":
            print("")
            player_hero.skill_p = 5
            print(player_hero.tactics_skill)
            print(player_hero.max_hp)
            player_hero.skill_point_question()
            print(player_hero.tactics_skill)
            print(player_hero.max_hp)
        elif debug_choice == "2":
                    print("")
                    obj = Item("dev object", 5, 5, 5)
                    player_hero.inventory.append(obj)
                    print(f"Inventory: {', '.join(str(item) for item in player_hero.inventory)}\n")
        elif debug_choice == "3":
            print("")
            error(0, "John Debug's place of residence")
        elif debug_choice == "4":
            error(fatal=True, message="Debug crash")
        elif debug_choice == "5":
            error(unusual=True, message="Debug unusual error")
        elif debug_choice == "6":
            print("")
            print(debug_town)
            debug_town.options()
        elif debug_choice == "7":
            Jane_Doe = Enemy("Jane Doe", int(input("Tier (Must be integer, increases party size and strength)> ")), )
        elif debug_choice == "print":
            print(player_hero)
            print("")
            print("Was (player) now (enemy)")
            print("")
            print(debug_enemy)
            print("")
            print("Was (enemy) now (town)")
            print("")
            print(debug_town)
            print("")
            print("Was (town) now (recruit)")
            print("")
            print(recruit)
            print("")
            print("Was (recruit) now (militia)")
            print("")
            print(militia)
            print("")
            print("Was (militia) now (warrior)")
            print("")
            print(warrior)
            print("")
            print("Was (warrior) now (veteran)")
            print("")
            print(veteran)
            print("")
            print("Was (veteran) now (man_at_arms)")
            print("")
            print(man_at_arms)
            print("")
            print("Was (man_at_arms) now (knight)")
            print("")
            print(knight)
        elif debug_choice == "give dev weapon":
            dev_weapon = Item("dev weapon", 500, 0, 5000)
            player_hero.inventory.append(dev_weapon)
        elif debug_choice == "give dev consumable":
            dev_consumable = Item("dev consumable", 0, 500, 500)
            player_hero.inventory.append(dev_consumable)
        elif debug_choice == "take damage":
            player_hero.take_damage(int(input("Damage amount > ")), "Jane Doe", bool(input("blunt? (type anything for yes, nothing for no) >")))
        elif debug_choice == "add party":
            player_hero.party.append("Dummy")
        elif debug_choice == "armours":
            print("""
            Rags: 0
            Gambeson: 15
            Chainmail: 30
            Lamellar: 65
            Plate: 80
            """)
        elif debug_choice == "events":
            print("""
            1: bandit attack
            """)
            debug_choice = input("> ")
            if debug_choice == "1":
                bandit_attack()
        elif debugging == False or debug_choice == "n":
            debugging = False
            print("Exiting debug mode")
            print("")
            print("")
            print("")
            print("")
            print("")
            print("")
            print("Welcome to")
            print(R"""
              ________            ____                              __                   __
             /_  __/ /_  ___     / __ )____ _____  ____  ___  _____/ /   ____  _________/ /
              / / / __ \/ _ \   / __  / __ `/ __ \/ __ \/ _ \/ ___/ /   / __ \/ ___/ __  / 
             / / / / / /  __/  / /_/ / /_/ / / / / / / /  __/ /  / /___/ /_/ / /  / /_/ /  
            /_/ /_/ /_/\___/  /_____/\__,_/_/ /_/_/ /_/\___/_/  /_____/\____/_/   \__,_/   
            """)
            print("""
                

            """)
            break
        else:
            pass

running = True
while running == True:
    current_loc = "Jane Town"
    player_hero = Player(str(input("Name your character: ")))
    if input("Enter debug mode (y/n): ") == "y":
        debugging = True
    else:
        debugging = False
    if player.alive == False:
        running = False
        break
    debug()
