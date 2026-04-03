from pydantic import BaseModel
from typing import Optional, Any


class ApiResponse(BaseModel):
    code: int = 200
    message: str = "success"
    data: Optional[Any] = None


def success_response(data=None, message="success") -> dict:
    return ApiResponse(code=200, message=message, data=data).model_dump()


def error_response(code=400, message="error", data=None) -> dict:
    return ApiResponse(code=code, message=message, data=data).model_dump()
