from importlib.machinery import SourceFileLoader
import sys

from collections.abc import MutableMapping
from pathlib import Path
from typing import Any, Callable, Iterator, Optional, Union

from py_config_runner.deprecated import (
    LOGGING_FORMATTER,
    setup_logger,
    add_logger_filehandler,
    set_seed,
)


def load_module(filepath: Union[str, Path]) -> Any:
    """Method to load module from file path

    Args:
        filepath (str or Path): path to module to load

    """
    filepath = Path(filepath)
    if not filepath.exists():
        raise ValueError(f"File '{filepath.as_posix()}' is not found")

    if not filepath.is_file():
        raise ValueError(f"Path '{filepath.as_posix()}' should be a file")

    return SourceFileLoader(filepath.stem, filepath.as_posix()).load_module()  # type: ignore[call-arg]


class ConfigObject(MutableMapping):
    """Lazy config object

    Args:
        filepath (str or Path): path to python configuration file

    Returns:
        ConfigObject

    Example:

    .. code-block:: python

        config = ConfigObject("/path/to/baseline.py")
        print(config)
        # For example, configuration file contains params: seed, ...

        print(config.seed, config["seed"], config.get("seed"))

    """

    def __init__(self, config_filepath: Union[str, Path], **kwargs: Any) -> None:
        """TODO: Implement this function"""
        object.__setattr__(self, '_filepath', config_filepath)
        object.__setattr__(self, '_kwargs', kwargs)
        object.__setattr__(self, '_config', None)
        object.__setattr__(self, '_loaded', False)

    def __getattr__(self, item: Any) -> Any:
        """TODO: Implement this function"""
        if item.startswith('_'):
            raise AttributeError(f"'{type(self).__name__}' object has no attribute '{item}'")
        self._load_if_not()
        if item in self._config:
            return self._config[item]
        raise AttributeError(f"'{type(self).__name__}' object has no attribute '{item}'")

    def __setattr__(self, name: str, value: Any) -> None:
        """TODO: Implement this function"""
        if name.startswith('_'):
            object.__setattr__(self, name, value)
        else:
            self._load_if_not()
            self._config[name] = value

    def __len__(self) -> int:
        """TODO: Implement this function"""
        self._load_if_not()
        return len(self._config)

    def __getitem__(self, item: Any) -> Any:
        """TODO: Implement this function"""
        self._load_if_not()
        return self._config[item]

    def __setitem__(self, name: Any, value: Any) -> None:
        """TODO: Implement this function"""
        self._load_if_not()
        self._config[name] = value

    def __delitem__(self, key) -> None:
        """TODO: Implement this function"""
        self._load_if_not()
        del self._config[key]

    def __iter__(self) -> Iterator:
        """TODO: Implement this function"""
        self._load_if_not()
        return iter(self._config)

    def get(self, item: Any, default_value: Optional[Any] = None) -> Any:
        """TODO: Implement this function"""
        self._load_if_not()
        return self._config.get(item, default_value)

    def __contains__(self, item: Any) -> bool:
        """TODO: Implement this function"""
        self._load_if_not()
        return item in self._config

    def _load_if_not(self) -> None:
        """TODO: Implement this function"""
        if not self._loaded:
            import importlib.util
            import sys
            
            # Load the Python file as a module
            spec = importlib.util.spec_from_file_location("config_module", self._filepath)
            config_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(config_module)
            
            # Extract all variables that don't start with underscore
            config_dict = {
                key: value for key, value in vars(config_module).items()
                if not key.startswith('_') and not callable(value) and not isinstance(value, type(sys))
            }
            
            # Update with any kwargs passed to constructor
            config_dict.update(self._kwargs)
            
            object.__setattr__(self, '_config', config_dict)
            object.__setattr__(self, '_loaded', True)

    def __repr__(self):
        """TODO: Implement this function"""
        self._load_if_not()
        return f"ConfigObject({dict(self._config)})"
