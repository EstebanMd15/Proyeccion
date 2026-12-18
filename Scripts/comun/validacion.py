"""Revision de los archivos ANTES de calcular.
Junta los problemas de todas las casillas y los muestra de una sola vez, con el nombre de la casilla,
para que el usuario corrija todo antes de volver a generar"""
import re

def _explicar(error):
    """Mensaje entendible para los errores de lectura más comúnes"""
    texto = str(error)
    if 'format cannot be determined' in texto or 'Unsupported format' in texto:
        return 'No es un archivo de Excel'
    hoja = re.search(r"Worksheet named '(.+)' not found", texto)
    if hoja:
        return f"no trae la hoja '{hoja.group(1)}'"
    return texto

class Revision:
    def __init__(self):
        self.errores = []

    def leer(self, casilla, lector, *args, columnas=(), recortar=False, vacio_ok=False, **kwargs):
        """Lee el archivo de una casilla con el lector(*arg, **kwargs) y revisa que traiga las columnas.
        recortar=True devuelve solo esas columnas; vacio_ok=True acepta un archivo sin filas.
        Si no sirve, anota el problema y devuelve None (la revision sigue con las demás casillas)"""
        try:
            df = lector(*args, **kwargs)
        except Exception as e:
            self.errores.append(f'{casilla}: no se pudo leer ({_explicar(e)}). Revisa que sea el archivo correcto.')
            return None
        faltan = [c for c in columnas if c not in df.columns]
        if faltan:
            self.errores.append(f'{casilla}: le faltan las columnas {", ".join(faltan)}. ''Revisa que sea el archivo correcto.')
            return None
        if df.empty and not vacio_ok:
            self.errores.append(f'{casilla}: el archivo no trae datos.')
            return None
        return df[list(columnas)] if recortar else df

    def bodega_cedi(self, casilla, df, es_cedi, col_bodega='Bodega'):
        """El valorizado CEDI y el de los Puntos tienen las mismas columnas; se distinguen por la bodega.
        es_cedi=True: la casilla espera el Valorizado CEDI (debe traer la bodega del CEDI).
        es_cedi=False: espera el Valorizado Puntos (debe traer bodegas que no son del CEDI)."""
        if df is None or col_bodega not in df.columns:
            return
        cedi = df[col_bodega].astype(str).str.upper().str.contains('CEDI')
        # Validacion si trae CEDI
        # Si la casilla es CEDI y no hay ninguna fila del CEDI:
        if es_cedi and not cedi.any():
            self.errores.append(f'{casilla}: no trae la bodega del CEDI (trae {df[col_bodega].nunique()} bodegas de puntos).'
                                ' ¿Subiste el Valorizado Puntos?')
        # Validacion si no trae Puntos
        # Si la casilla y todas las filas son del CEDI
        if not es_cedi and cedi.all():
            self.errores.append(f'{casilla}: solo trae la bodega del CEDI. '
                                '¿Subiste el Valorizado CEDI?')

    def solo_recibidos(self, casilla, df, col_estado='Recibido'):
        """La casilla de traslados Recibidos no puede traer solo traslados 'No Recibidos' (seria el archivo de transito)."""
        if df is None or col_estado not in df.columns:
            return
        estado = df[col_estado].dropna().astype(str).str.strip().str.upper()
        estado = estado[estado != '']   # Sin la fila del total, que viene vacía

        if not estado.empty and estado.eq('NO RECIBIDO').all():
            self.errores.append(f'{casilla}: solo trae traslados No Recibido. ¿Subiste los Traslados en Tránsito?')

    def terminar(self):
        """Si hubo problemas, un solo error para todos"""
        if self.errores:
            raise ValueError('Revisa estos archivos:\n' + '\n'.join(f'• {e}' for e in self.errores))
