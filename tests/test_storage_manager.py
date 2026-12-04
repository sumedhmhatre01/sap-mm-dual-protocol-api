from concurrent.futures import ThreadPoolExecutor

from app.storage import JSONStorageManager


def test_atomic_json_write():

    storage = JSONStorageManager()

    file_name = "atomic_test.json"

    original_data = [{"id": 1, "name": "Laptop"}]

    updated_data = [{"id": 1, "name": "Laptop"}, {"id": 2, "name": "Keyboard"}]

    try:

        storage.write_json(file_name, original_data)

        storage.write_json(file_name, updated_data)

        result = storage.read_json(file_name, [])

        assert result == updated_data

        print("Atomic write test passed.")

    finally:

        storage.data_dir.joinpath(file_name).unlink(missing_ok=True)


def test_concurrent_json_writes():

    storage = JSONStorageManager()

    file_name = "concurrency_test.json"

    def write_record(number):

        storage.write_json(file_name, [{"id": number}])

        return True

    try:

        with ThreadPoolExecutor(max_workers=10) as executor:

            results = list(executor.map(write_record, range(10)))

        assert len(results) == 10
        assert all(results)

        data = storage.read_json(file_name, [])

        assert isinstance(data, list)
        assert len(data) == 1
        assert 0 <= data[0]["id"] < 10

        print("Concurrent write test passed.")

    finally:

        storage.data_dir.joinpath(file_name).unlink(missing_ok=True)
