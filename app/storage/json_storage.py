import json
import os
import tempfile
import threading
import time

from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path
from typing import Any, ClassVar

from app.config import settings


class JSONStorageManager:
    """
    Manages JSON file storage with:
    - Safe file path validation
    - Thread-safe read and write operations
    - Shared file locks across instances
    - Atomic file replacement
    - Windows file replacement retry handling
    """

    # Shared locks across all JSONStorageManager instances
    _file_locks: ClassVar[dict[Path, threading.RLock]] = {}
    _locks_guard: ClassVar[threading.RLock] = threading.RLock()

    def __init__(self, data_dir: str | Path | None = None):
        self.data_dir = Path(data_dir or settings.DATA_DIR).resolve()
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def _get_file_path(self, file_name: str) -> Path:
        """
        Validate the filename and return its absolute path.
        Only JSON files directly inside the data directory are allowed.
        """

        if not isinstance(file_name, str) or not file_name.strip():
            raise ValueError("File name must be a non-empty string.")

        file_name = file_name.strip()

        if Path(file_name).name != file_name:
            raise ValueError("Directory paths are not allowed in file names.")

        if not file_name.lower().endswith(".json"):
            raise ValueError("Only JSON files are allowed.")

        file_path = (self.data_dir / file_name).resolve()

        if file_path.parent != self.data_dir:
            raise ValueError("Access outside the data directory is not allowed.")

        return file_path

    def _get_file_lock(self, file_path: Path) -> threading.RLock:
        """
        Return a shared reentrant lock for the specified file.
        """

        lock_key = file_path.resolve()

        with self._locks_guard:
            if lock_key not in self._file_locks:
                self._file_locks[lock_key] = threading.RLock()

            return self._file_locks[lock_key]

    @contextmanager
    def file_lock(self, file_name: str):
        """
        Public context manager for locking complete file operations.

        This is useful for repository operations that require
        a complete read-modify-write sequence.
        """

        file_path = self._get_file_path(file_name)
        lock = self._get_file_lock(file_path)

        with lock:
            yield

    def initialize_file(self, file_name: str, default_data: Any = None) -> None:
        """
        Create a JSON file with default data if it does not exist.
        """

        file_path = self._get_file_path(file_name)
        lock = self._get_file_lock(file_path)

        if default_data is None:
            default_data = []

        with lock:
            if not file_path.exists():
                self.write_json(file_name, default_data)

    def read_json(self, file_name: str, default_data: Any = None) -> Any:
        """
        Read and validate JSON data from a file.

        Returns a deep copy of default_data if the file does not exist.
        """

        file_path = self._get_file_path(file_name)
        lock = self._get_file_lock(file_path)

        with lock:

            if not file_path.exists():
                return deepcopy(default_data)

            try:
                with file_path.open("r", encoding="utf-8") as file:
                    data = json.load(file)

                return data

            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON format in {file_name}: {error}"
                ) from error

            except OSError as error:
                raise RuntimeError(f"Unable to read {file_name}: {error}") from error

    def write_json(self, file_name: str, data: Any) -> None:
        """
        Write JSON data using a temporary file and atomic replacement.

        Retries os.replace() when Windows temporarily denies access
        to the destination file.
        """

        file_path = self._get_file_path(file_name)

        # Validate and serialize before modifying the file
        try:
            serialized_data = json.dumps(
                data, indent=4, ensure_ascii=False, allow_nan=False
            )

        except (TypeError, ValueError) as error:
            raise ValueError(
                f"Invalid data supplied for {file_name}: {error}"
            ) from error

        lock = self._get_file_lock(file_path)
        temp_path = None

        with lock:
            try:

                # Create temporary file in the same directory
                with tempfile.NamedTemporaryFile(
                    mode="w",
                    encoding="utf-8",
                    newline="\n",
                    dir=self.data_dir,
                    prefix=f".{file_path.name}.",
                    suffix=".tmp",
                    delete=False,
                ) as temp_file:

                    temp_path = Path(temp_file.name)

                    temp_file.write(serialized_data)
                    temp_file.write("\n")

                    # Flush Python buffers
                    temp_file.flush()

                    # Request operating-system synchronization
                    os.fsync(temp_file.fileno())

                # Replace original file after temporary file is closed.
                # Retry briefly if Windows temporarily locks the destination.
                max_attempts = 5

                for attempt in range(max_attempts):
                    try:
                        os.replace(temp_path, file_path)
                        temp_path = None
                        break

                    except PermissionError:
                        if attempt == max_attempts - 1:
                            raise

                        time.sleep(0.1 * (attempt + 1))

            except OSError as error:
                raise RuntimeError(f"Unable to write {file_name}: {error}") from error

            finally:

                # Remove temporary file if replacement did not succeed
                if temp_path is not None and temp_path.exists():
                    try:
                        temp_path.unlink()
                    except OSError:
                        pass
