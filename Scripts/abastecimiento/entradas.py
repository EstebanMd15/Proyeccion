import pandas as pd
import numpy as np
from Scripts.abastecimiento import config

# Columnas del Maestro con las marcas S/N y el nombre con el que salen en el Excel
MARCAS_MAESTRO = {'Refrigerado?': 'Cadena de Frío', 'Medicamento de alto costo': 'Alto Costo',
                  'Restringido o controlado': 'MCE'}

def transito_desde_archivo(df, recibidos=False, col_codigo='Codigo', col_destino='Bodega Destino',
                           col_cantidad='Unidades', col_estado='Recibido'):
    df = df.copy()
    if col_estado in df.columns:
        no_recibido = df[col_estado].astype(str).str.strip().str.upper() == 'NO RECIBIDO'
        df = df[~no_recibido] if recibidos else df[no_recibido]
    cod = df[col_codigo].astype(str).str.strip().str.replace(r'\.0$', '', regex=True)

    por_nombre = {' '.join(suc.upper().split()): c for c, suc in config.BODEGAS_ABASTECIMIENTO.items()}
    bod = df[col_destino].astype(str).str.upper().str.split().str.join(' ').map(por_nombre)
    tmp = df.assign(**{'CODIGO': cod, 'CODIGO BODEGA': bod}).dropna(subset=['CODIGO BODEGA'])
    serie = tmp.groupby(['CODIGO', 'CODIGO BODEGA'])[col_cantidad].sum()
    serie = serie[serie > 0]
    return serie.reset_index(name='Transito')

def pendientes_desde_archivo(df, col_codigo="Cod. Artículo", col_bodega="Bodega",col_eps="Npmbre EPS",
                             col_pendientes="Cant. Pendiente"):
    df = df.copy()
    codigo = df[col_codigo].astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    por_nombre = {' '.join(suc.upper().split()): c for c, suc in config.BODEGAS_ABASTECIMIENTO.items()}
    bodega = df[col_bodega].astype(str).str.upper().str.split().str.join(' ').map(por_nombre)
    cant_pendiente = pd.to_numeric(df[col_pendientes], errors='coerce').fillna(0)
    es_fomag = df[col_eps].astype(str).str.upper().str.contains('FIDEICOMISOS', na=False)
    cantidad_fomag = np.where(es_fomag, cant_pendiente, 0)
    tmp = pd.DataFrame({'CODIGO': codigo, 'CODIGO BODEGA': bodega, 'Pendientes': cant_pendiente,
                        'Pendientes_Fomag': cantidad_fomag})
    tmp = tmp.dropna(subset=['CODIGO BODEGA'])
    pend = tmp.groupby(['CODIGO', 'CODIGO BODEGA'], as_index=False)[['Pendientes', 'Pendientes_Fomag']].sum()
    return pend[pend['Pendientes'] > 0].reset_index(drop=True)

def stock_puntos_desde_archivo(df, col_codigo='Codigo Articulo', col_bodega='cod Bod', col_cantidad='Unidades'):
    """Stock de cada código en cada punto, desde el Valorizado Puntos. El archivo ya trae el código del punto
    (cod Bod). Los negativos cuentan como 0 y solo entran los puntos activos en config."""
    df = df.copy()
    codigo = df[col_codigo].astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    bodega = df[col_bodega].astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    cantidad = pd.to_numeric(df[col_cantidad], errors='coerce').fillna(0).clip(lower=0)
    tmp = pd.DataFrame({'CODIGO': codigo, 'CODIGO BODEGA': bodega, 'Stock_Punto': cantidad})
    tmp = tmp[tmp['CODIGO BODEGA'].isin(config.BODEGAS_ABASTECIMIENTO)]
    stock = tmp.groupby(['CODIGO', 'CODIGO BODEGA'], as_index=False)['Stock_Punto'].sum()
    return stock[stock['Stock_Punto'] > 0].reset_index(drop=True)

def stock_cedi_desde_archivo(df, col_codigo='Codigo Articulo', col_cantidad='Unidades'):
    """Stock total del CEDI por código, sumando todos los lotes del mismo código.
    Devuelve dict {codigo: unidades}, solo con unidades > 0."""
    df = df.copy()
    cod = df[col_codigo].astype(str).str.strip().replace(r'\.0$', '', regex=True)
    uni = pd.to_numeric(df[col_cantidad], errors='coerce').fillna(0)
    serie = uni.groupby(cod).sum()
    serie = serie[serie > 0]
    return serie.to_dict()

def lotes_repartibles_desde_archivo(df, hoy=None, meses_minimos=0, col_codigo='Codigo Articulo', col_lote='Lote',
                                    col_venc='Fecha Lote', col_cantidad='Unidades', col_desc='Descripcion', col_lab='Grupo'):
    hoy = pd.Timestamp(hoy) if hoy is not None else pd.Timestamp.today().normalize()
    df = df.copy()
    cod = df[col_codigo].astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    venc = pd.to_datetime(df[col_venc], errors='coerce')
    uni = pd.to_numeric(df[col_cantidad], errors='coerce').fillna(0)
    limite = hoy + pd.DateOffset(months=meses_minimos)

    ok = (venc.notna() & (venc >= limite) & (venc.dt.year >= hoy.year) & (uni > 0)
    & ~cod.str.upper().str.startswith('CONT'))
    out = pd.DataFrame({
        'CODIGO': cod[ok],
        'Descripcion': df[col_desc].astype(str).str.strip()[ok] if col_desc in df.columns else '',
        'Laboratorio': df[col_lab].astype(str).str.strip()[ok] if col_lab in df.columns else '',
        'Lote': df[col_lote].astype(str).str.strip()[ok],
        'Vence': venc[ok],
        'Unidades': uni[ok].astype('int64'),
    })
    return out.sort_values(['CODIGO', 'Vence']).reset_index(drop=True)

def molecula_por_codigo(df_todo, col_codigo='Codigo', col_mol='Codigo_Molecula'):
    c = df_todo[col_codigo].astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    return pd.Series(df_todo[col_mol].astype(str).str.strip().values, index=c)

def dias_guarda_desde_proyeccion(df):
    """Lead time + días de seguridad de Dispensación con los que se calculó la proyección.
    Recibe la hoja Parametros del Excel de proyección leída con header=None."""
    param = dict(zip(df.iloc[:, 0].astype(str).str.strip(), df.iloc[:, 1]))
    dias = 0
    for nombre in ['DISPENSACIÓN - Lead Time (días)', 'DISPENSACIÓN - Días de Seguridad']:
        valor = pd.to_numeric(param.get(nombre), errors='coerce')
        if pd.isna(valor):
            raise ValueError(f"La hoja Parametros de la Proyección no trae '{nombre}'")
        dias += int(valor)
    return dias

def pedidos_canal_desde_proyeccion(df, col_codigo='Codigo'):
    df = df.copy()
    cod = df[col_codigo].astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    out = pd.DataFrame({
        'CODIGO': cod,
        'Pedir_Disp': pd.to_numeric(df['Pedir Dispensacion Total sin CEDI'],
                                    errors='coerce').fillna(0),
        'Pedir_Rem': pd.to_numeric(df['Pedir Remisiones sin CEDI'],
                                   errors='coerce').fillna(0),
        'Nec_Disp': pd.to_numeric(df['Necesidad_Disp'], errors='coerce').fillna(0),
        'Nec_Rem': pd.to_numeric(df['Necesidad_Rem'], errors='coerce').fillna(0),
        'Rotacion_Disp': df['Rotacion_Dispensacion'].astype(str).str.strip(),
    })
    return out.groupby('CODIGO', as_index=False).agg(
        Pedir_Disp=('Pedir_Disp', 'sum'), Pedir_Rem=('Pedir_Rem', 'sum'),
        Nec_Disp=('Nec_Disp', 'sum'), Nec_Rem=('Nec_Rem', 'sum'),
        Rotacion_Disp=('Rotacion_Disp', 'first'))

def info_producto_desde_maestro(maestro, col_codigo='Codigo'):
    cols = ['Nombre', 'Presentación', 'Grupo', 'Pastillas', 'Nombre Comercial', 'Ultimo Costo']
    info = maestro[[col_codigo] + cols + list(MARCAS_MAESTRO)].copy()
    # Normalizar el código igual que en el motor y renombrarlo a CODIGO
    info[col_codigo] = info[col_codigo].astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    # Marcas en S/N: S si el Maestro trae SI / S / X / 1 / VERDADERO; vacío o cualquier otro valor es N
    for c in MARCAS_MAESTRO:
        v = info[c].astype(str).str.strip().str.upper()
        info[c] = np.where(v.str.startswith('S') | v.isin(['X', '1', '1.0', 'TRUE', 'VERDADERO']), 'S', 'N')
    info = info.rename(columns={col_codigo: 'CODIGO', 'Nombre': 'Descripción', **MARCAS_MAESTRO})
    info = info.drop_duplicates(subset='CODIGO', keep='first')
    return info

def obtener_unidades_redondeo(maestro, col_codigo="Codigo", col_pastillas="Cantidad Pastillas"):
    """Unidad de redondeo del reparto por código.
        Cantidad Pastillas >= UMBRAL_BLISTER -> se usa la columna del blister; si no, la caja.
        Devuelve {codigo: (unidad, por_blister)}. Unidad 0 = ese código no se redondea."""
    #Código y pastillas en un mismo formato
    cod = maestro[col_codigo].astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    pastillas = pd.to_numeric(maestro[col_pastillas], errors='coerce').fillna(0)

    # Busca la columna del blister sin importar mayusculas ni espacios
    buscada = config.COLUMNA_BLISTER.strip().lower()
    col_blister = next((c for c in maestro.columns if str(c).strip().lower() == buscada), None)
    if col_blister is None:
        blister = pd.Series(0, index=maestro.index) #Maestro sin columna, no se redondea por blister

    else:
        blister = pd.to_numeric(maestro[col_blister], errors='coerce').fillna(0)

    # redondear a blister desde el umbral (112 incluido), si no a caja
    por_blister = pastillas >= config.UMBRAL_BLISTER
    unidad = np.where(por_blister, blister, pastillas)

    #Una entrada por código
    tabla = pd.DataFrame({"CODIGO": cod, "Unidad": unidad, "Por_Blister": por_blister})
    tabla = tabla.drop_duplicates('CODIGO')
    return {c: (u, b) for c, u, b in zip(tabla['CODIGO'], tabla['Unidad'], tabla['Por_Blister'])}

def filtrar_fomag_sin_contrato(df, codigos_fomag, col_codigo='CODIGO', col_cliente='SIGLA_COMERCIAL_CLIENTE',
                               sigla_fomag='FIDEICOMISOS'):
    df =df.copy()
    cod = df[col_codigo].astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    es_fomag = df[col_cliente].astype(str).str.upper().str.contains(sigla_fomag.upper(), na=False)
    sin_contrato = ~cod.isin(codigos_fomag)
    quitar = es_fomag & sin_contrato
    return df[~quitar].copy()