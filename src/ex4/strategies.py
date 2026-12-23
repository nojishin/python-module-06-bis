from abc import ABC, abstractmethod

from ex3.capabilities import TransformCapability
lazy from ex3.creatures import Creature


class InvalidStrategyError(Exception):
    def __init__(
        self,
        message: str = "Invalid creature for this strategy",
    ) -> None:
        super().__init__(message)


class BattleStrategy(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def is_valid(self, creature: Creature) -> bool:
        pass

    @abstractmethod
    def act(self, creature: Creature) -> list[str]:
        pass


class NormalStrategy(BattleStrategy):
    name = "Normal"

    # ARG002: every creature is valid for this strategy
    def is_valid(self, creature: Creature) -> bool:  # noqa: ARG002
        return True

    def act(self, creature: Creature) -> list[str]:
        return [creature.attack()]


class AggressiveStrategy(BattleStrategy):
    name = "Aggressive"

    def is_valid(self, creature: Creature) -> bool:
        return isinstance(creature, TransformCapability)

    def act(self, creature: Creature) -> list[str]:
        if not isinstance(creature, TransformCapability):
            msg = (
                f"Invalid Creature '{creature.name}' "
                "for this aggressive strategy"
            )
            raise InvalidStrategyError(msg)
        return [
            creature.transform(),
            creature.attack(),
            creature.revert(),
        ]
