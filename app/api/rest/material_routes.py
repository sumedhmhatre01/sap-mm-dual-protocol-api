from fastapi import APIRouter, HTTPException, status

from app.schemas.material import MaterialCreate, MaterialUpdate
from app.services.material_service import MaterialService

router = APIRouter(
    prefix="/materials",
    tags=["Materials"],
)

material_service = MaterialService()


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
)
def create_material(material_data: MaterialCreate):
    try:
        return material_service.create_material(material_data)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.get("/")
def get_all_materials():
    return material_service.get_all_materials()


@router.get("/{material_id}")
def get_material_by_id(material_id: str):
    material = material_service.get_material_by_id(material_id)

    if material is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Material '{material_id}' not found.",
        )

    return material


@router.put("/{material_id}")
def update_material(material_id: str, update_data: MaterialUpdate):
    try:
        material = material_service.update_material(
            material_id,
            update_data,
        )

        if material is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Material '{material_id}' not found.",
            )

        return material

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.delete("/{material_id}")
def delete_material(material_id: str):
    try:
        material = material_service.delete_material(material_id)

        if material is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Material '{material_id}' not found.",
            )

        return {
            "message": "Material deleted successfully.",
            "material_id": material_id,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
