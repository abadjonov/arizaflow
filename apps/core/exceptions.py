from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler


class BusinessError(APIException):
    status_code = 400
    default_code = "business_error"
    default_detail = "Biznes qoida buzildi."

    def __init__(self, code: str, detail: str, status_code: int | None = None) -> None:
        if status_code is not None:
            self.status_code = status_code
        super().__init__(detail=detail, code=code)
        self.error_code = code


def custom_exception_handler(exc: Exception, context: dict) -> Response | None:
    response = exception_handler(exc, context)
    if response is None:
        return None

    if isinstance(exc, BusinessError):
        response.data = {
            "detail": str(exc.detail),
            "code": exc.error_code,
        }
        response.status_code = exc.status_code
        return response

    if (
        isinstance(exc, APIException)
        and isinstance(response.data, dict)
        and "detail" in response.data
        and "code" not in response.data
    ):
        codes = exc.get_codes()
        if isinstance(codes, str):
            response.data["code"] = codes

    return response
