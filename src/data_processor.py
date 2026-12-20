from abc import ABC, abstractmethod
from typing import Any


class DataProcessor(ABC):
    def __init__(self) -> None:
        self._queue: list[str] = []
        self._next_rank = 0

    @abstractmethod
    def validate(self, data: Any) -> bool:  # noqa: ANN401 - accepts any input
        pass

    @abstractmethod
    def ingest(self, data: Any) -> None:  # noqa: ANN401 - subclasses narrow it
        pass

    def output(self) -> tuple[int, str]:
        if not self._queue:
            msg = "No data to output"
            raise IndexError(msg)
        item = self._queue.pop(0)
        rank = self._next_rank
        self._next_rank += 1
        return rank, item


class NumericProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:  # noqa: ANN401 - accepts any input
        if isinstance(data, list):
            return all(isinstance(x, (int, float)) for x in data)
        return isinstance(data, (int, float))

    # PYI041: subject requires both int and float
    def ingest(
        self,
        data: int | float | list[int | float],  # noqa: PYI041
    ) -> None:
        if not self.validate(data):
            msg = "Improper numeric data"
            raise TypeError(msg)
        if isinstance(data, list):
            self._queue.extend(str(x) for x in data)
        else:
            self._queue.append(str(data))


class TextProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:  # noqa: ANN401 - accepts any input
        if isinstance(data, list):
            return all(isinstance(x, str) for x in data)
        return isinstance(data, str)

    def ingest(self, data: str | list[str]) -> None:
        if not self.validate(data):
            msg = "Improper text data"
            raise TypeError(msg)
        if isinstance(data, list):
            self._queue.extend(data)
        else:
            self._queue.append(data)


class LogProcessor(DataProcessor):
    def _is_log(self, item: object) -> bool:
        return isinstance(item, dict) and all(
            isinstance(k, str) and isinstance(v, str) for k, v in item.items()
        )

    def validate(self, data: Any) -> bool:  # noqa: ANN401 - accepts any input
        if isinstance(data, list):
            return all(self._is_log(x) for x in data)
        return self._is_log(data)

    def ingest(self, data: dict[str, str] | list[dict[str, str]]) -> None:
        if not self.validate(data):
            msg = "Improper log data"
            raise TypeError(msg)
        if isinstance(data, list):
            self._queue.extend(": ".join(x.values()) for x in data)
        else:
            self._queue.append(": ".join(data.values()))


def main() -> None:
    print("=== Code Nexus - Data Processor ===")
    print()

    print("Testing Numeric Processor...")
    numeric_processor = NumericProcessor()
    print(f"Trying to validate input '42': {numeric_processor.validate(42)}")
    print(
        "Trying to validate input 'Hello': "
        f"{numeric_processor.validate('Hello')}",
    )
    print("Test invalid ingestion of string 'foo' without prior validation:")
    try:
        numeric_processor.ingest("foo")
    except TypeError as e:
        print(f"Got exception: {e}")
    numeric_data: list[int | float] = [1, 2, 3, 4, 5]
    print(f"Processing data: {numeric_data}")
    numeric_processor.ingest(numeric_data)
    print("Extracting 3 values...")
    for _ in range(3):
        rank, value = numeric_processor.output()
        print(f"Numeric value {rank}: {value}")
    print()

    print("Testing Text Processor...")
    text_processor = TextProcessor()
    print(f"Trying to validate input '42': {text_processor.validate(42)}")
    print(
        "Trying to validate input 'Hello': "
        f"{text_processor.validate('Hello')}",
    )
    text_data = ["Hello", "Nexus", "World"]
    print(f"Processing data: {text_data}")
    text_processor.ingest(text_data)
    print("Extracting 1 value...")
    rank, value = text_processor.output()
    print(f"Text value {rank}: {value}")
    print()

    print("Testing Log Processor...")
    log_processor = LogProcessor()
    print(
        f"Trying to validate input 'Hello': {log_processor.validate('Hello')}",
    )
    log_data = [
        {"log_level": "NOTICE", "log_message": "Connection to server"},
        {"log_level": "ERROR", "log_message": "Unauthorized access!!"},
    ]
    print(f"Trying to validate log data: {log_processor.validate(log_data)}")
    print(f"Processing data: {log_data}")
    log_processor.ingest(log_data)
    print("Extracting 2 values...")
    for _ in range(2):
        rank, value = log_processor.output()
        print(f"Log entry {rank}: {value}")


if __name__ == "__main__":
    main()
