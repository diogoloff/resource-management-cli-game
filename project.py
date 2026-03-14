import re
import json
import sys
from pathlib import Path
from datetime import datetime, timedelta

# Dicionario que representa a produção base
BASE_PRODUCTION = {
    "sawmill": 30,
    "quarry": 20,
    "gold_mine": 10
}

# Dicionario que representa as construções específicas de recursos
BUILDING_RESOURCE = {
    "sawmill": "wood",
    "quarry": "stone",
    "gold_mine": "gold"
}

# Dicionario que representa o custo base de upgrade
BUILDING_COSTS = {
    "sawmill":    {"wood": 60,  "stone": 30,  "gold": 10},
    "quarry":     {"wood": 50,  "stone": 40,  "gold": 10},
    "gold_mine":  {"wood": 80,  "stone": 60,  "gold": 20},
    "warehouse":  {"wood": 120, "stone": 120, "gold": 40}
}

# Dicionario que representa os nomes das construções
BUILDING_NAMES = {
    "sawmill": "Sawmill",
    "quarry": "Quarry",
    "gold_mine": "Gold Mine",
    "warehouse": "Warehouse"
}

# Dicionario que representa os icones utilizados para recursos
RESOURCE_ICONS = {
    "wood": "🪵 ",
    "stone": "🪨 ",
    "gold": "🪙 "
}

# Dicionario que representa os icones utilizados para construções
BUILDING_ICONS = {
    "sawmill": "🪓",
    "quarry": "⛏️ ",
    "gold_mine": "💰",
    "warehouse": "📦"
}

WAREHOUSE_BASE = 300 # Tamanho base do depósito
GAME_SPEED = 100.0 # Fator base para o tempo de jogo
MAX_BUILDING_LEVEL = 10 # Level máximo das construções

# Algumas cores utilizadas nos textos para dar um aspecto amigavel
COLOR_RED = "\033[91m"
COLOR_GREEN = "\033[92m"
COLOR_RESET = "\033[0m"

# Retorna a produção por hora
def getProductionPerHour(state, building):
    try:
        level = state["buildings"][building]
        base = BASE_PRODUCTION[building]
        return int(base * level * GAME_SPEED)
    except KeyError as e:
        print(f"Missing key in game state: {e}. Application will be closed.")
        sys.exit(1)
    except TypeError:
        print("Invalid data type found while calculating production. Application will be closed.")
        sys.exit(1)


# Retorna em quanto tempo o deposito estará cheio
def formatTimeToFill(currentAmount, limit, productionPerHour):
    if currentAmount >= limit:
        return "Full"

    remaining = limit - currentAmount
    hoursToFill = remaining / productionPerHour

    if hoursToFill < 1:
        return "<1h"

    roundedHours = int(hoursToFill)

    if (hoursToFill - roundedHours) > 0:
        roundedHours += 1

    if roundedHours >= 24:
        days = roundedHours // 24

        if roundedHours % 24 != 0:
            days += 1

        return f"{days}d"

    return f"{roundedHours}h"

# Retorna o limite do depósito
def getWarehouseLimit(state):
    try:
        warehouseLevel = state["buildings"]["warehouse"]
        return warehouseLevel * WAREHOUSE_BASE
    except KeyError:
        print("Key 'warehouse' not found in save file. Application will be closed.")
        sys.exit(1)
    except TypeError:
        print("Invalid warehouse level in save file. Application will be closed.")
        sys.exit(1)

# Simula um login de usuário
def login():
    pattern = r"^[a-z0-9]+([._-]?[a-z0-9]+)*$"
    user = ""

    while (user == ""):
        user = input("Login: ").strip().lower()

        if (user != ""):
            user = user.replace(" ", "_")

        if (not re.fullmatch(pattern, user)):
            print("Invalid user")
            user = ""

    return user

# Retorna o local onde é salvo a persistencia que esta sendo feita em arquivo JSON
def getSavePath(user):
    savesDir = Path("saves")
    savesDir.mkdir(exist_ok=True)
    return savesDir / f"{user}.json"

# Cria um novo jogo
def createNewGame(user):
    now = datetime.now().isoformat()

    state = {
        "player": user,
        "resources": {
            BUILDING_RESOURCE["sawmill"]: 300,
            BUILDING_RESOURCE["quarry"]: 150,
            BUILDING_RESOURCE["gold_mine"]: 50,
        },
        "last_update": {
            BUILDING_RESOURCE["sawmill"]: now,
            BUILDING_RESOURCE["quarry"]: now,
            BUILDING_RESOURCE["gold_mine"]: now,
        },
        "buildings": {
            "sawmill": 1,
            "quarry": 1,
            "gold_mine": 1,
            "warehouse": 1
        },
        "created_at": now
    }

    return state

# Retorna o tempo decorrido entre a atualização de recursos
def getElapsedSeconds(lastUpdateStr):
    try:
        lastUpdate = datetime.fromisoformat(lastUpdateStr)
        elapsedSeconds = int((datetime.now() - lastUpdate).total_seconds())

        if (elapsedSeconds < 0):
            print("last_update cannot be in the future. Application will be closed.")
            sys.exit(1)

    except KeyError:
         print("Key 'last_update' not found in save file. Application will be closed.")
         sys.exit(1)
    except ValueError:
         print("Invalid date format in 'last_update'. Application will be closed.")
         sys.exit(1)

    return elapsedSeconds

# Atualiza os recursos
def updateResources(state):
    try:
        limit = getWarehouseLimit(state)

        for building in BUILDING_RESOURCE:
            resource = BUILDING_RESOURCE[building]

            elapsedSeconds = getElapsedSeconds(state["last_update"][resource])

            if (elapsedSeconds <= 0):
                continue

            level = state["buildings"][building]
            base = BASE_PRODUCTION[building]
            hourProduction = base * level * GAME_SPEED
            secProduction = hourProduction / 3600

            production = secProduction * elapsedSeconds

            if (int(production) <= 0):
                continue

            production += state["resources"][resource]

            if (production > limit):
                production = limit

            state["resources"][resource] = int(production)

            lastUpdate = datetime.fromisoformat(state["last_update"][resource])
            newLastUpdate = lastUpdate + timedelta(seconds=elapsedSeconds)
            state["last_update"][resource] = newLastUpdate.isoformat()

    except KeyError as e:
        print(f"Missing key in game state: {e}. Application will be closed.")
        sys.exit(1)

    except TypeError:
        print("Invalid data type found in save file. Application will be closed.")
        sys.exit(1)

# Atualiza as construções
def upgradeBuilding(state):
    updateResources(state)

    buildings = list(state["buildings"].keys())

    while True:

        resourceStr = ""
        for building  in BUILDING_RESOURCE:
            resource = BUILDING_RESOURCE[building]
            icon = RESOURCE_ICONS[resource]
            currentAmount = state["resources"][resource]

            if (resourceStr != ""):
                resourceStr = resourceStr + "  "

            resourceStr = resourceStr + f"{icon} {currentAmount:<4}"

        print()
        print("Upgrade Building", "   ", resourceStr)
        print("════════════════════════════════════════════════════════════")

        index = 0

        for building in state["buildings"]:

            index += 1

            level = state["buildings"][building]
            if (level >= MAX_BUILDING_LEVEL):
                print(f"{COLOR_RED}{index} - {BUILDING_NAMES[building]:<12}{COLOR_RESET} : Level {level} (MAX)")
                continue

            nextLevel = level + 1
            baseCosts = BUILDING_COSTS[building]

            scaledWood = baseCosts["wood"] * level
            scaledStone = baseCosts["stone"] * level
            scaledGold = baseCosts["gold"] * level

            if (state["resources"]["wood"] >= scaledWood):
                woodColor = COLOR_GREEN
            else:
                woodColor = COLOR_RED

            if (state["resources"]["stone"] >= scaledStone):
                stoneColor = COLOR_GREEN
            else:
                stoneColor = COLOR_RED

            if (state["resources"]["gold"] >= scaledGold):
                goldColor = COLOR_GREEN
            else:
                goldColor = COLOR_RED

            if (state["resources"]["wood"] < scaledWood) or (state["resources"]["stone"] < scaledStone) or (state["resources"]["gold"] < scaledGold):
                itemColor = COLOR_RED
            else:
                itemColor = COLOR_RESET

            print(
                f"{itemColor}{index} - {BUILDING_NAMES[building]:<12}{COLOR_RESET} " f": Level {level} → {nextLevel} |",
                RESOURCE_ICONS["wood"], f"{woodColor:<4}{scaledWood:<4}{COLOR_RESET}",
                RESOURCE_ICONS["stone"], f"{stoneColor:<4}{scaledStone:<4}{COLOR_RESET}",
                RESOURCE_ICONS["gold"], f"{goldColor:<4}{scaledGold:<4}{COLOR_RESET}"
            )

        print("99 - Cancel")

        option = input("Choose a building: ").strip()

        if (option == "99"):
            return None

        if (option not in ["1", "2", "3", "4"]):
            print("Invalid option. Please choose a valid building.")
            continue

        selectedBuilding = buildings[int(option) - 1]
        return selectedBuilding

# Salva a atualização de uma construção, aumentando o seu level e consumindo os recursos
def applyBuildingUpgrade(state, building, savePath):
    if (building == None):
        return

    level = state["buildings"][building]

    if (level >= MAX_BUILDING_LEVEL):
        print(f"{BUILDING_NAMES[building]} is already at max level.")
        return

    baseCosts = BUILDING_COSTS[building]
    scaledWood = baseCosts["wood"] * level
    scaledStone = baseCosts["stone"] * level
    scaledGold = baseCosts["gold"] * level

    if (state["resources"]["wood"] < scaledWood) or (state["resources"]["stone"] < scaledStone) or (state["resources"]["gold"] < scaledGold):
        print("Insufficient resources")
        return

    state["buildings"][building] = level + 1
    state["resources"]["wood"] = state["resources"]["wood"] - scaledWood
    state["resources"]["stone"] = state["resources"]["stone"] - scaledStone
    state["resources"]["gold"] = state["resources"]["gold"] - scaledGold

    saveGame(state, savePath)
    print(BUILDING_ICONS[building], f"{BUILDING_NAMES[building]} upgraded to level {state['buildings'][building]}!")

# Mostra a produção de recursos e as construções
def showStatus(state):
    try:
        updateResources(state)

        warehouseLimit = getWarehouseLimit(state)

        print()
        print("👤", f"Player: {state['player']}")
        print("════════════════════════════")

        print()
        print("📦", "Resources")
        print("────────────────────────────")
        for building  in BUILDING_RESOURCE:
            resource = BUILDING_RESOURCE[building]
            icon = RESOURCE_ICONS[resource]

            currentAmount = state["resources"][resource]
            productionPerHour = getProductionPerHour(state, building)
            timeToFill = formatTimeToFill(currentAmount, warehouseLimit, productionPerHour)

            print(icon,
                  f"{resource.capitalize():<6}: {state['resources'][resource]} / {warehouseLimit:<4}",
                  "|",
                  f"+{productionPerHour:<3}/h | Fill: {timeToFill}")

        print()
        print("🧱", "Buildings")
        print("────────────────────────────")
        for building  in state["buildings"]:
            level = state["buildings"][building]
            icon = BUILDING_ICONS[building]
            print(icon, f"{BUILDING_NAMES[building]:<12}: Level {level}")

        print()
    except KeyError as e:
        print(f"Missing key in game state: {e}. Application will be closed.")
        sys.exit(1)
    except TypeError:
        print("Invalid data type found in save file. Application will be closed.")
        sys.exit(1)

# Salva efetivamente o arquivo JSON de persistencia
def saveGame(state, savePath):
    try:
        with open(savePath, "w", encoding="utf-8") as file:
            json.dump(state, file, indent=4)
    except OSError:
        print("Could not save game file. Application will be closed.")
        sys.exit(1)
    except TypeError:
        print("Invalid game state for JSON serialization. Application will be closed.")
        sys.exit(1)

# Cria ou carrega um novo game (persistencia com base no nome do login)
def loadOrCreateGame(user, savePath):
    try:
        if savePath.exists():
            with open(savePath, "r", encoding="utf-8") as file:
                state = json.load(file)
            print("Load game")
        else:
            state = createNewGame(user)
            saveGame(state, savePath)
            print("New game")

        return state

    except OSError:
        print("Could not open save file. Application will be closed.")
        sys.exit(1)
    except json.JSONDecodeError:
        print("Save file is corrupted or invalid JSON. Application will be closed.")
        sys.exit(1)

# Menu do jogo
def mainMenu():
    while True:
        print()
        print("Main Menu")
        print("════════════════════════════")
        print("1 - Show status")
        print("2 - Upgrade building")
        print("3 - Quit")
        option = input("Option: ").strip()

        if option in ["1", "2", "3"]:
            return option

        print("Invalid option. Please choose 1, 2 or 3.")

# Iniciaalização da aplicação
def main():
    user = login()
    savePath = getSavePath(user)
    state = loadOrCreateGame(user, savePath)

    while True:
        option = mainMenu()

        if option == "1":
            showStatus(state)
        elif option == "2":
            building = upgradeBuilding(state)
            applyBuildingUpgrade(state, building, savePath)
        elif option == "3":
            print("Bye!")
            sys.exit(0)


if __name__ == "__main__":
    main()
