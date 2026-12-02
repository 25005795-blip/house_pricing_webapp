"""Formatos legibles para el usuario de negocio."""

from datetime import datetime, tzinfo

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_legible(iso_utc: str, zona: tzinfo | None = None) -> str:
    """'2026-12-02T02:06:07.39Z' → '1 de diciembre de 2026, 20:06:07' en Guatemala (UTC−6).

    Sin `zona` se usa la hora local del equipo donde corre la app.
    """
    fecha = datetime.fromisoformat(iso_utc.replace("Z", "+00:00")).astimezone(zona)
    return f"{fecha.day} de {MESES[fecha.month - 1]} de {fecha.year}, {fecha:%H:%M:%S}"
