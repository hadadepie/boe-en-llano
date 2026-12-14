"""Fechas y legislatura fijas, en un solo sitio: lo único que hay que tocar al cambiar de legislatura."""

from datetime import date

LEGISLATURA = "XV"       # en números romanos (Congreso)
LEGISLATURA_NUM = 15     # en número (Senado)
INICIO_PLENO = date(2023, 8, 17)  # constitución de las Cortes de la XV legislatura
FIN_PLENO = date(2026, 10, 6)     # disolución: después, no hay votaciones del Pleno
# La XV acaba al constituirse las nuevas Cortes (Real Decreto 806/2026, art. 5: BOE-A-2026-20742).
# Las cifras del informe llegan como máximo al día anterior.
FIN_XV = date(2026, 12, 23)
