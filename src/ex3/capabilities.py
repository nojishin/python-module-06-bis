from abc import ABC, abstractmethod


class TransformCapability(ABC):
    # default for each instance; assigning on self does not affect others
    transformed: bool = False

    @abstractmethod
    def transform(self) -> str:
        pass

    @abstractmethod
    def revert(self) -> str:
        pass
