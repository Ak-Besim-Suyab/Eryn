from data import RACES
from data.schema.race import ATTRIBUTES

races = ["human", "elf"]

for race_name in races:
    race = RACES.get(race_name)
    print(f"{race_name}: {race.get(ATTRIBUTES)}")