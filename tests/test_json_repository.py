import pytest

from app.repositories import JSONRepository
from app.storage import JSONStorageManager


@pytest.fixture
def repository(tmp_path):

    storage = JSONStorageManager(data_dir=tmp_path)

    return JSONRepository(
        file_name="test_materials.json", id_field="material_id", storage=storage
    )


def test_create_record(repository):

    material = {
        "material_id": "MAT1001",
        "description": "Laptop",
        "material_group": "IT",
    }

    result = repository.create(material)

    assert result["material_id"] == "MAT1001"

    assert len(repository.get_all()) == 1


def test_get_by_id(repository):

    repository.create({"material_id": "MAT1001", "description": "Laptop"})

    result = repository.get_by_id("MAT1001")

    assert result is not None
    assert result["description"] == "Laptop"


def test_update_record(repository):

    repository.create({"material_id": "MAT1001", "description": "Laptop"})

    result = repository.update("MAT1001", {"description": "Business Laptop"})

    assert result["description"] == "Business Laptop"


def test_delete_record(repository):

    repository.create({"material_id": "MAT1001", "description": "Laptop"})

    result = repository.delete("MAT1001")

    assert result is not None
    assert repository.get_all() == []


def test_search_records(repository):

    repository.create(
        {"material_id": "MAT1001", "description": "Laptop", "material_group": "IT"}
    )

    repository.create(
        {"material_id": "MAT1002", "description": "Keyboard", "material_group": "IT"}
    )

    results = repository.search({"description": "lap"})

    assert len(results) == 1
    assert results[0]["material_id"] == "MAT1001"


def test_duplicate_record(repository):

    material = {"material_id": "MAT1001", "description": "Laptop"}

    repository.create(material)

    with pytest.raises(ValueError):
        repository.create(material)


def test_update_non_existing_record(repository):

    result = repository.update("MAT9999", {"description": "Unknown"})

    assert result is None


def test_delete_non_existing_record(repository):

    result = repository.delete("MAT9999")

    assert result is None


def test_record_id_cannot_be_changed(repository):

    repository.create({"material_id": "MAT1001", "description": "Laptop"})

    with pytest.raises(ValueError):
        repository.update("MAT1001", {"material_id": "MAT1002"})
