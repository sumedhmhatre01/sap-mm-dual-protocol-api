from fastapi import APIRouter, HTTPException, status

from app.schemas.vendor import VendorCreate, VendorUpdate
from app.services.vendor_service import VendorService

router = APIRouter(
    prefix="/vendors",
    tags=["Vendors"],
)

vendor_service = VendorService()


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
)
def create_vendor(vendor_data: VendorCreate):
    try:
        return vendor_service.create_vendor(vendor_data)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.get("/")
def get_all_vendors():
    return vendor_service.get_all_vendors()


@router.get("/{vendor_id}")
def get_vendor_by_id(vendor_id: str):
    vendor = vendor_service.get_vendor_by_id(vendor_id)

    if vendor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vendor '{vendor_id}' not found.",
        )

    return vendor


@router.put("/{vendor_id}")
def update_vendor(vendor_id: str, update_data: VendorUpdate):
    try:
        vendor = vendor_service.update_vendor(
            vendor_id,
            update_data,
        )

        if vendor is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Vendor '{vendor_id}' not found.",
            )

        return vendor

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.delete("/{vendor_id}")
def delete_vendor(vendor_id: str):
    try:
        vendor = vendor_service.delete_vendor(vendor_id)

        if vendor is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Vendor '{vendor_id}' not found.",
            )

        return {
            "message": "Vendor deleted successfully.",
            "vendor_id": vendor_id,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
