from fastapi import APIRouter, HTTPException, status

from app.schemas.material import MaterialCreate, MaterialUpdate
from app.services.material_service import MaterialService

router = APIRouter()

material_service = MaterialService()


@router.get("/Materials", tags=["OData V2 - Materials"])
def get_materials():

    materials = material_service.get_all_materials()

    return {"d": {"results": materials}}


@router.get(
    "/Materials('{material_id}')",
    tags=["OData V2 - Materials"],
)
def get_material_by_id(material_id: str):

    material = material_service.get_material_by_id(material_id)

    if material is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Material not found.",
        )

    return {"d": material}


@router.post(
    "/Materials",
    tags=["OData V2 - Materials"],
    status_code=status.HTTP_201_CREATED,
)
def create_material(material_data: MaterialCreate):

    try:
        material = material_service.create_material(material_data)

        return {"d": material}

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.put(
    "/Materials('{material_id}')",
    tags=["OData V2 - Materials"],
)
def update_material(
    material_id: str,
    update_data: MaterialUpdate,
):

    try:
        material = material_service.update_material(
            material_id,
            update_data,
        )

        if material is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Material not found.",
            )

        return {"d": material}

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.delete(
    "/Materials('{material_id}')",
    tags=["OData V2 - Materials"],
)
def delete_material(material_id: str):

    try:
        material = material_service.delete_material(material_id)

        if material is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Material not found.",
            )

        return {
            "d": {
                "message": "Material deleted successfully.",
                "material_id": material_id,
            }
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
