import math
import sys
from typing import Any, TypeAlias

Limits: TypeAlias = tuple[float, float]


class PropParameterError(ValueError):
    def __init__(self, field_path: str, problem: str) -> None:
        super().__init__(f"{field_path}: {problem}")
        self.field_path = field_path
        self.problem = problem

    def in_file(self, file_path: str) -> "PropParameterError":
        return PropParameterError(f"{file_path}: {self.field_path}", self.problem)


class FieldReader:
    def __init__(self, value: Any, path: str) -> None:
        self._value = value
        self._path = path

    @property
    def path(self) -> str:
        return self._path

    def child_path(self, key: str) -> str:
        return f"{self._path}.{key}" if self._path else key

    def has(self, key: str) -> bool:
        return key in self._mapping()

    def keys(self) -> tuple[str, ...]:
        return tuple(self._mapping())

    def reject_unknown(self, allowed: tuple[str, ...]) -> None:
        unknown = sorted(key for key in self._mapping() if key not in allowed)
        if unknown:
            raise PropParameterError(self._path or "prop", f"unknown fields {unknown}")

    def items(self, key: str, count_limits: tuple[int, int]) -> tuple["FieldReader", ...]:
        values = self._list(key, count_limits)
        path = self.child_path(key)
        return tuple(FieldReader(value, f"{path}[{index}]") for index, value in enumerate(values))

    def child(self, key: str) -> "FieldReader":
        return FieldReader(self._required(key, dict, "an object"), self.child_path(key))

    def text(self, key: str) -> str:
        value = self._required(key, str, "a string")
        if not value:
            raise PropParameterError(self.child_path(key), "must not be empty")
        return value

    def flag(self, key: str, default: bool) -> bool:
        if not self.has(key):
            return default
        return self._required(key, bool, "true or false")

    def number(self, key: str, limits: Limits) -> float:
        return self._checked(self.child_path(key), self._required(key, (int, float), "a number"), limits)

    def integer(self, key: str, limits: tuple[int, int], default: int) -> int:
        if not self.has(key):
            return default
        return self.whole(key, limits)

    def whole(self, key: str, limits: tuple[int, int]) -> int:
        value = self.number(key, (float(limits[0]), float(limits[1])))
        if not value.is_integer():
            raise PropParameterError(self.child_path(key), f"must be a whole number, is {value}")
        return int(value)

    def numbers(self, key: str, count_limits: tuple[int, int], limits: Limits) -> tuple[float, ...]:
        path = self.child_path(key)
        return tuple(
            self._checked(f"{path}[{index}]", value, limits)
            for index, value in enumerate(self._list(key, count_limits))
        )

    def vectors(
        self, key: str, count_limits: tuple[int, int], components: int, limits: Limits
    ) -> tuple[tuple[float, ...], ...]:
        return tuple(item.components(components, limits) for item in self.items(key, count_limits))

    def components(self, count: int, limits: Limits) -> tuple[float, ...]:
        if not isinstance(self._value, list) or len(self._value) != count:
            raise PropParameterError(self._path, f"must be a list of {count} numbers")
        return tuple(self._checked(f"{self._path}[{index}]", value, limits) for index, value in enumerate(self._value))

    def vector(
        self, key: str, count: int, limits: Limits, default: tuple[float, ...] | None = None
    ) -> tuple[float, ...]:
        if not self.has(key) and default is not None:
            return default
        if not self.has(key):
            raise PropParameterError(self.child_path(key), "missing")
        return FieldReader(self._mapping()[key], self.child_path(key)).components(count, limits)

    def _list(self, key: str, count_limits: tuple[int, int]) -> list[Any]:
        values = self._required(key, list, "a list")
        if not count_limits[0] <= len(values) <= count_limits[1]:
            raise PropParameterError(
                self.child_path(key),
                f"needs {count_limits[0]} to {count_limits[1]} entries, has {len(values)}",
            )
        return values

    def _mapping(self) -> dict[str, Any]:
        if not isinstance(self._value, dict):
            raise PropParameterError(self._path or "prop", "must be an object")
        return self._value

    def _required(self, key: str, expected_type: type | tuple[type, ...], description: str) -> Any:
        mapping = self._mapping()
        if key not in mapping:
            raise PropParameterError(self.child_path(key), "missing")
        value = mapping[key]
        if isinstance(value, bool) and expected_type is not bool:
            raise PropParameterError(self.child_path(key), f"must be {description}")
        if not isinstance(value, expected_type):
            raise PropParameterError(self.child_path(key), f"must be {description}")
        return value

    @staticmethod
    def _checked(path: str, value: Any, limits: Limits) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise PropParameterError(path, "must be a number")
        if isinstance(value, int) and abs(value) > sys.float_info.max:
            raise PropParameterError(path, "is too large for a number")
        if not math.isfinite(value):
            raise PropParameterError(path, f"must be finite, is {value}")
        if not limits[0] <= value <= limits[1]:
            raise PropParameterError(path, f"{value} is outside [{limits[0]}, {limits[1]}]")
        return float(value)
