from fastapi import APIRouter, Depends, File, UploadFile

from app.auth.dependencies import require_roles
from app.models.user import User
from app.services.storage_service import StorageService
from app.utils.enums import UserRole

router = APIRouter(prefix="/uploads", tags=["Uploads"])


@router.post("/product-image")
def upload_product_image(
    file: UploadFile = File(...),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)),
) -> dict:
    url = StorageService().upload_public_file(file, folder="products")
    return {"url": url}
