from fastapi import APIRouter, HTTPException, status

from app.schemas.vendor import VendorCreate, VendorUpdate
from app.services.vendor_service import VendorService

router = APIRouter()

vendor_service = VendorService()


@router.get("/Vendors", tags=["OData V2 - Vendors"])
def get_vendors():

    vendors = vendor_service.get_all_vendors()

    return {"d": {"results": vendors}}


@router.get(
    "/Vendors('{vendor_id}')",
    tags=["OData V2 - Vendors"],
)
def get_vendor_by_id(vendor_id: str):

    vendor = vendor_service.get_vendor_by_id(vendor_id)

    if vendor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vendor not found.",
        )

    return {"d": vendor}


@router.post(
    "/Vendors",
    tags=["OData V2 - Vendors"],
    status_code=status.HTTP_201_CREATED,
)
def create_vendor(vendor_data: VendorCreate):

    try:
        vendor = vendor_service.create_vendor(vendor_data)

        return {"d": vendor}

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.put(
    "/Vendors('{vendor_id}')",
    tags=["OData V2 - Vendors"],
)
def update_vendor(
    vendor_id: str,
    update_data: VendorUpdate,
):

    try:
        vendor = vendor_service.update_vendor(
            vendor_id,
            update_data,
        )

        if vendor is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vendor not found.",
            )

        return {"d": vendor}

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.delete(
    "/Vendors('{vendor_id}')",
    tags=["OData V2 - Vendors"],
)
def delete_vendor(vendor_id: str):

    try:
        vendor = vendor_service.delete_vendor(vendor_id)

        if vendor is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vendor not found.",
            )

        return {
            "d": {
                "message": "Vendor deleted successfully.",
                "vendor_id": vendor_id,
            }
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
