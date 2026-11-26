"""Pasarela a la Data API de Supabase, conservando políticas RLS."""
import requests
from django.conf import settings

class SupabaseAPIError(Exception):
    def __init__(self, message, status=502):
        super().__init__(message)
        self.status = status


def supabase_request(method, path, *, token=None, params=None, payload=None, files=None, elevated=False):
    key = settings.SUPABASE_SECRET_KEY if elevated else settings.SUPABASE_PUBLISHABLE_KEY
    if not key or not settings.SUPABASE_URL:
        raise SupabaseAPIError("Supabase no está configurado", 503)
    headers = {"apikey": key, "Accept": "application/json"}
    if elevated:
        headers["Authorization"] = "Bearer " + key
    elif token:
        headers["Authorization"] = "Bearer " + token
    else:
        # Clave pública en cabecera apikey; nunca usar service_role en el navegador.
        headers["Authorization"] = "Bearer " + key
    if method.upper() in ("POST", "PATCH", "DELETE"):
        headers["Prefer"] = "return=representation"
    try:
        response = requests.request(method, settings.SUPABASE_URL + path,
                                    params=params, json=payload, files=files,
                                    headers=headers, timeout=18)
    except requests.RequestException:
        raise SupabaseAPIError("No se pudo conectar a Supabase") from None
    try:
        content = response.json() if response.content else None
    except ValueError:
        content = None
    if response.status_code >= 400:
        msg = content.get("message") or content.get("error") if isinstance(content,dict) else None
        # No filtrar mensajes técnicos sensibles al navegador.
        raise SupabaseAPIError(str(msg or "Solicitud rechazada por Supabase")[:160],
                               response.status_code if response.status_code in (400,401,403,404,409,422,429) else 502)
    return content
