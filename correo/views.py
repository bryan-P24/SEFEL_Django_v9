"""send_mail() como mailtest, pero con autenticación, permisos y configuración SMTP segura."""
from django.conf import settings
from django.core.mail import send_mail
from rest_framework import permissions,status,serializers
from rest_framework.response import Response
from rest_framework.views import APIView
from cotizaciones.auth import SupabaseAuthentication

class CorreoPruebaSerializer(serializers.Serializer):
    mensaje=serializers.CharField(min_length=5,max_length=500)

class EnviarCorreoPruebaAPIView(APIView):
    authentication_classes=[SupabaseAuthentication]
    permission_classes=[permissions.IsAuthenticated]

    def post(self,request):
        if not request.user.is_staff:
            return Response({"error":"Solo administrador"},status=403)
        if not settings.SEFEL_ENABLE_EMAIL_TESTS or settings.EMAIL_BACKEND.endswith("console.EmailBackend"):
            return Response({"error":"SMTP real aún no configurado. No se envió correo."},status=503)
        serializer=CorreoPruebaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            # Solo al propio correo verificado del administrador; no permite spam a terceros.
            n=send_mail(subject="Prueba SMTP Django - SEFEL",
                        message=serializer.validated_data["mensaje"],
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[request.user.email],fail_silently=False)
        except Exception:
            return Response({"error":"No se pudo enviar el correo. Revisa la configuración SMTP."},status=502)
        return Response({"enviados":n},status=status.HTTP_200_OK)
