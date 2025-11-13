from django.conf import settings
from transbank.common.integration_type import IntegrationType
from transbank.webpay.webpay_plus.transaction import Transaction

# Configurar el SDK en modo integración
def configure_transbank():
    Transaction.commerce_code = settings.TRANSBANK_COMMERCE_CODE
    Transaction.api_key = settings.TRANSBANK_API_KEY
    if settings.TRANSBANK_ENVIRONMENT == "INTEGRATION":
        Transaction.integration_type = IntegrationType.TEST
    else:
        Transaction.integration_type = IntegrationType.LIVE