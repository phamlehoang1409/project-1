from fastapi import HTTPException, status

def raise_bad_request(message: str = "Yêu cầu không hợp lệ"):
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)

def raise_unauthorized(message: str = "Token không hợp lệ hoặc đã hết hạn"):
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=message,
        headers={"WWW-Authenticate": "Bearer"},
    )

def raise_forbidden(message: str = "Bạn không có quyền thực hiện hành động này"):
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=message)

def raise_not_found(message: str = "Không tìm thấy dữ liệu"):
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)
