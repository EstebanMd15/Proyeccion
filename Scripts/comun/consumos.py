"""Consumos de Dispensacion y Remisiones desde MySQL, mes por mes.
Un mes a la vez tarda ~17 s; varios meses juntos tardan minutos (MySQL agrupa en disco).
Los meses de hace 2 meses o mas ya no cambian: se guardan en el servidor la primera vez y despues se leen de ahi.
El mes en curso y el anterior siempre se consultan (la carga del mes puede ir atrasada)."""
from pathlib import Path

import pandas as pd

from Scripts.comun import db

CARPETA = Path('Datos/CACHE_CONSUMOS')   # Datos/ no se versiona
CONSULTAS = {'dispensacion': db.consultar_dispensacion, 'remisiones': db.consultar_remisiones,
             'abastecimiento': db.consultar_abastecimiento}
# Si cambia lo que cuenta una consulta, cambia su nombre aqui: los meses guardados con la regla anterior ya no se leen.
GUARDADO = {'dispensacion': 'dispensacion_sin_AA', 'abastecimiento': 'abastecimiento_sin_AA'}


def _mes(texto):
    """'2026_09' o '2026-09' -> periodo mensual"""
    return pd.Period(str(texto).strip().replace('_', '-'), freq='M')


def meses_entre(desde, hasta):
    """Meses del rango en formato 2026_09"""
    return [f'{p.year}_{p.month:02d}' for p in pd.period_range(_mes(desde), _mes(hasta), freq='M')]


def se_guarda(mes, hoy=None):
    """Solo se guardan los meses de hace 2 meses o mas"""
    actual = pd.Period(hoy or pd.Timestamp.today(), freq='M')
    return _mes(mes) < actual - 1


def consumo(fuente, desde, hasta, hoy=None):
    """Consumo de 'dispensacion', 'remisiones' o 'abastecimiento' entre dos meses.
    Devuelve (tabla, meses que no tienen datos en la base)."""
    meses = meses_entre(desde, hasta)
    if not meses:
        raise ValueError("El mes 'Desde' es posterior al mes 'Hasta'.")
    CARPETA.mkdir(parents=True, exist_ok=True)
    partes, sin_datos = [], []
    for mes in meses:
        guardado = CARPETA / f'{GUARDADO.get(fuente, fuente)}_{mes}.pkl'
        if guardado.exists():
            df = pd.read_pickle(guardado)
        else:
            df = CONSULTAS[fuente](mes, mes)
            if not df.empty and se_guarda(mes, hoy):
                df.to_pickle(guardado)
        if df.empty:
            sin_datos.append(mes)
        partes.append(df)
    return pd.concat(partes, ignore_index=True), sin_datos
