# payments/webpay_plus.py
from django.conf import settings
from django.urls import reverse

from transbank.webpay.webpay_plus.transaction import Transaction
from transbank.common.options import WebpayOptions
from transbank.common.integration_type import IntegrationType

# Usa settings si existen, si no, caes a las credenciales de INTEGRACIÓN (TEST)
COMMERCE_CODE = getattr(settings, "TBK_COMMERCE_CODE", "597055555532")  # Webpay Plus integración
API_KEY       = getattr(settings, "TBK_API_KEY", "579B532A7440BB0C9079DED94D31EA1615BACEB56610332264630D42D0A36B1C")
ENV           = getattr(settings, "TBK_ENV", "TEST")  # "TEST" o "LIVE"

def _get_integration_type():
    return IntegrationType.PRODUCTION if ENV.upper() in ("LIVE", "PRODUCTION") else IntegrationType.TEST

def _get_transaction() -> Transaction:
    """
    Crea una instancia de Transaction con las credenciales configuradas.
    Evita imports que no existen en algunas versiones del SDK.
    """
    opts = WebpayOptions(
        commerce_code=COMMERCE_CODE,
        api_key=API_KEY,
        integration_type=_get_integration_type(),
    )
    return Transaction(options=opts)

# payments/webpay_plus.py (añade si no los tienes)
def _get_attr_or_key(obj, name, default=None):
    if obj is None:
        return default
    if hasattr(obj, name):
        return getattr(obj, name)
    if isinstance(obj, dict):
        return obj.get(name, default)
    return default

def crear_transaccion_webpay(request, buy_order: str, session_id: str, amount: int):
    """
    Crea la transacción y devuelve (url_tbk, token_ws).
    """
    if not isinstance(amount, int) or amount <= 0:
        raise ValueError("El monto debe ser un entero positivo.")

    return_url = request.build_absolute_uri(reverse("webpay_confirm"))

    tx = _get_transaction()
    resp = tx.create(
        buy_order=buy_order,
        session_id=session_id,
        amount=amount,
        return_url=return_url,
    )
    url_tbk  = _get_attr_or_key(resp, "url")
    token_ws = _get_attr_or_key(resp, "token")
    if not url_tbk or not token_ws:
        raise RuntimeError(f"Respuesta inesperada de Webpay.create(): {resp}")
    return url_tbk, token_ws

def confirmar_transaccion_webpay(token_ws: str):
    from transbank.webpay.webpay_plus.transaction import Transaction
    from transbank.common.options import WebpayOptions
    from transbank.common.integration_type import IntegrationType
    from django.conf import settings

    COMMERCE_CODE = getattr(settings, "TBK_COMMERCE_CODE", "597055555532")
    API_KEY       = getattr(settings, "TBK_API_KEY", "579B532A7440BB0C9079DED94D31EA1615BACEB56610332264630D42D0A36B1C")
    ENV           = getattr(settings, "TBK_ENV", "TEST")

    itype = IntegrationType.PRODUCTION if ENV.upper() in ("LIVE", "PRODUCTION") else IntegrationType.TEST
    tx = Transaction(options=WebpayOptions(COMMERCE_CODE, API_KEY, itype))
    return tx.commit(token=token_ws)
