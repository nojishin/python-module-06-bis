from ex3 import CreatureFactory, FlameFactory, TransformCreatureFactory
from ex4 import (
    AggressiveStrategy,
    BattleStrategy,
    InvalidStrategyError,
    NormalStrategy,
)


def battle(opponents: list[tuple[CreatureFactory, BattleStrategy]]) -> None:
    fighters = [
        (factory.create_base(), strategy) for factory, strategy in opponents
    ]
    entries = ", ".join(
        f"({creature.name}+{strategy.name})" for creature, strategy in fighters
    )

    print(f" [ {entries} ]")
    print("*** Tournament ***")
    fighter_count = len(fighters)
    print(f"{fighter_count} opponents involved")

    try:
        for i in range(fighter_count):
            for j in range(i + 1, fighter_count):
                first, first_strategy = fighters[i]
                second, second_strategy = fighters[j]

                print()
                print("* Battle *")
                print(first.describe())
                print(" vs.")
                print(second.describe())
                print(" now fight!")
                print("\n".join(first_strategy.act(first)))
                print("\n".join(second_strategy.act(second)))
    except InvalidStrategyError as e:
        print(f"Battle error, aborting tournament: {e}")


def main() -> None:
    print("Tournament 0 (basic)")
    flame_factory = FlameFactory()
    transform_factory = TransformCreatureFactory()
    normal_strategy = NormalStrategy()
    aggressive_strategy = AggressiveStrategy()
    battle(
        [
            (flame_factory, normal_strategy),
            (transform_factory, aggressive_strategy),
        ],
    )
    print()

    print("Tournament 1 (error)")
    battle(
        [
            (transform_factory, aggressive_strategy),
            (flame_factory, aggressive_strategy),
        ],
    )


if __name__ == "__main__":
    main()
