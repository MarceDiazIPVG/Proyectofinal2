from django.apps import AppConfig
import logging

class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'

    def ready(self):
        """
        ✅ Al iniciar el servidor:
          1) Elimina todas las sesiones guardadas (para evitar sesiones antiguas)
          2) Limpia el caché si está habilitado
          3) Configura automáticamente Transbank Webpay Plus (modo integración)
        """
        logger = logging.getLogger(__name__)

        # ===========================================
        # 1) Limpiar sesiones almacenadas en base de datos
        # ===========================================
        try:
            from django.contrib.sessions.models import Session
            deleted, _ = Session.objects.all().delete()
            logger.info(f"🗑️ Sessions purged on boot: {deleted}")
        except Exception as e:
            logger.warning(f"⚠️ Could not purge DB sessions on boot: {e}")

        # ===========================================
        # 2) Limpiar caché de Django (si se usa)
        # ===========================================
        try:
            from django.core.cache import cache
            cache.clear()
            logger.info("💨 Cache cleared on boot.")
        except Exception as e:
            logger.warning(f"⚠️ Could not clear cache on boot: {e}")

        # ===========================================
        # 3) Configurar Transbank automáticamente
        # ===========================================
        try:
            from django.conf import settings
            from transbank.webpay.webpay_plus.transaction import Transaction
            from transbank.common.integration_type import IntegrationType

            Transaction.commerce_code = getattr(settings, "TRANSBANK_COMMERCE_CODE", "597055555532")
            Transaction.api_key = getattr(settings, "TRANSBANK_API_KEY", "579B532A7440BB0C")

            env = getattr(settings, "TRANSBANK_ENVIRONMENT", "INTEGRATION").upper()
            if env == "INTEGRATION":
                Transaction.integration_type = IntegrationType.TEST
                logger.info("💳 Transbank configurado en modo INTEGRACIÓN.")
            else:
                Transaction.integration_type = IntegrationType.LIVE
                logger.info("💳 Transbank configurado en modo PRODUCCIÓN.")

        except Exception as e:
            logger.warning(f"⚠️ No se pudo configurar Transbank automáticamente: {e}")


