from abc import ABC, abstractmethod
from typing import Any, Protocol


class DataProcessor(ABC):
    def __init__(self) -> None:
        self._queue: list[str] = []
        self._next_rank = 0

    @property
    @abstractmethod
    def name(self) -> str:
        pass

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

    def remaining(self) -> int:
        return len(self._queue)

    def total(self) -> int:
        # _next_rank equals the number of items already output
        return self._next_rank + self.remaining()


class NumericProcessor(DataProcessor):
    name = "Numeric Processor"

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
    name = "Text Processor"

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
    name = "Log Processor"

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


class ExportPlugin(Protocol):
    def process_output(self, data: list[tuple[int, str]]) -> None:
        pass


class CsvExportPlugin:
    def _escape(self, value: str) -> str:
        if any(char in value for char in ',"\r\n'):
            return '"' + value.replace('"', '""') + '"'
        return value

    def process_output(self, data: list[tuple[int, str]]) -> None:
        line = ",".join(self._escape(value) for _, value in data)
        line.encode("utf-8")  # raises UnicodeEncodeError on lone surrogates
        print("CSV Output:")
        print(line)


JSON_ESCAPES = {
    '"': '\\"',
    "\\": "\\\\",
    "\b": "\\b",
    "\f": "\\f",
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
}


class JsonExportPlugin:
    def _escape_char(self, char: str) -> str:
        if char in JSON_ESCAPES:
            return JSON_ESCAPES[char]
        if char <= "\x1f":  # other control characters (U+0000 to U+001F)
            return f"\\u{ord(char):04x}"
        return char

    def _escape(self, value: str) -> str:
        value.encode("utf-8")  # raises UnicodeEncodeError on lone surrogates
        return "".join(self._escape_char(char) for char in value)

    def process_output(self, data: list[tuple[int, str]]) -> None:
        items = ", ".join(
            f'"item_{rank}": "{self._escape(value)}"' for rank, value in data
        )
        print("JSON Output:")
        print("{" + items + "}")


class DataStream:
    def __init__(self) -> None:
        self._processors: list[DataProcessor] = []

    def register_processor(self, proc: DataProcessor) -> None:
        self._processors.append(proc)

    def process_stream(self, stream: list[Any]) -> None:
        for element in stream:
            for proc in self._processors:
                if proc.validate(element):
                    proc.ingest(element)
                    break
            else:  # no processor accepted the element
                print(
                    "DataStream error - "
                    f"Can't process element in stream: {element}",
                )

    def print_processors_stats(self) -> None:
        print("== DataStream statistics ==")
        if not self._processors:
            print("No processor found, no data")
            return
        for proc in self._processors:
            print(
                f"{proc.name}: total {proc.total()} items processed, "
                f"remaining {proc.remaining()} on processor",
            )

    def output_pipeline(self, nb: int, plugin: ExportPlugin) -> None:
        for proc in self._processors:
            count = min(nb, proc.remaining())
            data = [proc.output() for _ in range(count)]
            plugin.process_output(data)


def main() -> None:
    print("=== Code Nexus - Data Pipeline ===")
    print()

    print("Initialize Data Stream...")
    data_stream = DataStream()
    data_stream.print_processors_stats()
    print()

    print("Registering Processors")
    for proc in (NumericProcessor(), TextProcessor(), LogProcessor()):
        data_stream.register_processor(proc)
    print()

    first_batch = [
        "Hello world",
        [3.14, -1, 2.71],
        [
            {
                "log_level": "WARNING",
                "log_message": "Telnet access! Use ssh instead",
            },
            {"log_level": "INFO", "log_message": "User wil is connected"},
        ],
        42,
        ["Hi", "five"],
    ]
    print(f"Send first batch of data on stream: {first_batch}")
    data_stream.process_stream(first_batch)
    print()

    data_stream.print_processors_stats()
    print()

    print("Send 3 processed data from each processor to a CSV plugin:")
    data_stream.output_pipeline(3, CsvExportPlugin())
    print()

    data_stream.print_processors_stats()
    print()

    second_batch = [
        21,
        ["I love AI", "LLMs are wonderful", "Stay healthy"],
        [
            {"log_level": "ERROR", "log_message": "500 server crash"},
            {
                "log_level": "NOTICE",
                "log_message": "Certificate expires in 10 days",
            },
        ],
        [32, 42, 64, 84, 128, 168],
        "World hello",
    ]
    print(f"Send another batch of data: {second_batch}")
    data_stream.process_stream(second_batch)
    print()

    data_stream.print_processors_stats()
    print()

    print("Send 5 processed data from each processor to a JSON plugin:")
    data_stream.output_pipeline(5, JsonExportPlugin())
    print()

    data_stream.print_processors_stats()


if __name__ == "__main__":
    main()
