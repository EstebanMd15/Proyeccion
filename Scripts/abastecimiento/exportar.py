import pandas as pd
import numpy as np

from openpyxl.styles import PatternFill

from Scripts.comun.excel import limpiar_df
from Scripts.comun.fechas import etiqueta_mes
from Scripts.abastecimiento import config
from Scripts.comun import config as config_comun
from Scripts.abastecimiento.entradas import filtrar_fomag_sin_contrato

COLORES_ESTADO = {'SE ENVIA': 'D9EAD3', 'NO SE ENVIA': 'FF9B9B', 'SIN STOCK': 'FFE699', 'SIN ROTACIÓN': 'D9D9D9'}


def construir_matriz(reparto, col_codigo='CODIGO', col_bodega='CODIGO BODEGA', col_valor='Unidades'):
    activas = list(config.BODEGAS_ABASTECIMIENTO.keys())
    # Orden de bodegas por MAYOR CONSUMO (Ponderado total, desc), solo activas
    orden = (reparto.groupby(col_bodega)[col_valor].sum()
             .reindex(activas).fillna(0)
             .sort_values(ascending=False).index.tolist())
    matriz = reparto.pivot_table(index=col_codigo, columns=col_bodega,
                                 values=col_valor, aggfunc='sum', fill_value=0)
    matriz = matriz.reindex(columns=orden, fill_value=0)   # <- ahora 'orden', no config keys
    matriz['Total control'] = matriz.sum(axis=1)
    matriz = matriz.reset_index()
    return matriz

def construir_matriz_transito(transito, matriz_ref, info, col_codigo='CODIGO', col_bodega='CODIGO BODEGA'):
    orden = [c for c in matriz_ref.columns if c in config.BODEGAS_ABASTECIMIENTO]
    mt = transito.pivot_table(index=col_codigo, columns=col_bodega,
                                values='Transito', aggfunc='sum', fill_value=0)
    mt = mt.reindex(columns=orden, fill_value=0)
    mt['Total Tránsito'] = mt.sum(axis=1)
    mt = mt.reset_index()
    mt = mt.merge(info, on=col_codigo, how='left')
    info_cols = [c for c in info.columns if c != col_codigo]
    bodegas = [c for c in mt.columns if c not in info_cols + [col_codigo, 'Total Tránsito']]
    orden_cols = [col_codigo] + info_cols + bodegas + ['Total Tránsito']
    return mt[orden_cols]

def enriquecer_matriz(matriz, info, transito_total, col_codigo='CODIGO'):
    matriz = matriz.copy()
    # Comentario
    riesgo = set(config_comun.CODIGOS_MATRIZ_RIESGO)
    matriz['Comentario'] = np.where(matriz[col_codigo].isin(riesgo), config_comun.TEXTO_MATRIZ, '')
    # Total en tránsito por código (0 si no tiene)
    matriz['Total Tránsito'] = matriz[col_codigo].map(transito_total).fillna(0)
    # Pegar info de producto
    matriz = matriz.merge(info, on=col_codigo, how='left')
    # Reordenar: CODIGO, info, Comentario, Total Tránsito, bodegas..., Total control
    info_cols = [c for c in info.columns if c != col_codigo]
    bodegas = [c for c in matriz.columns
               if c not in info_cols + [col_codigo, 'Comentario', 'Total Tránsito', 'Total control']]
    orden = [col_codigo] + info_cols + ['Comentario'] + bodegas + ['Total control', 'Total Tránsito']
    return matriz[orden]

def hoja_pesos(pond, col_bodega='CODIGO BODEGA'):
    #Sumar el ponderado de todos los códigos por bodega
    por_bodega = pond.groupby(col_bodega)['Ponderado'].sum()

    total_general = por_bodega.sum()

    tabla = por_bodega.reset_index()
    tabla['Sucursal'] = tabla[col_bodega].map(config.BODEGAS_ABASTECIMIENTO)
    tabla['% Global'] = (tabla['Ponderado'] / total_general * 100).round(2) if total_general else 0

    tabla = tabla.sort_values('% Global', ascending=False).reset_index(drop=True)

    return tabla[[col_bodega, 'Sucursal', 'Ponderado', '% Global']]

def hoja_consumos(df, codigos_fomag, info, col_periodo='PERIODO', col_codigo='CODIGO', col_bodega='CODIGO BODEGA',
                  col_cantidad='CONSUMO TOTAL', col_cliente='SIGLA_COMERCIAL_CLIENTE', sigla_fomag='FIDEICOMISOS',
                  mes_visual=False):
    df = filtrar_fomag_sin_contrato(df, codigos_fomag, col_codigo=col_codigo)
    df[col_bodega] = df[col_bodega].astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    df[col_codigo] = df[col_codigo].astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    df = df[df[col_bodega].isin(config.BODEGAS_ABASTECIMIENTO)]

    periodos = sorted(df[col_periodo].unique())
    visual = []
    if mes_visual:
        visual, periodos = periodos[-1:], periodos[:-1]
    meses = periodos[-3:]
    pesos_mes = dict(zip(meses, [0.20, 0.30, 0.50]))
    df = df[df[col_periodo].isin(meses + visual)]

    llaves = [col_codigo, col_bodega]
    h = (df.pivot_table(index=llaves, columns=col_periodo, values=col_cantidad, aggfunc='sum', fill_value=0).reindex(columns=meses + visual, fill_value=0))
    h['Demanda Mensual'] = sum(h[m] * pesos_mes[m] for m in meses)
    fom = df[df[col_cliente].astype(str).str.upper().str.contains(sigla_fomag.upper(), na=False)]
    fom = fom.assign(Pond=fom[col_cantidad] * fom[col_periodo].map(pesos_mes))
    h['Demanda FOMAG'] = fom.groupby(llaves)['Pond'].sum().reindex(h.index).fillna(0)
    h['Demanda NUEVA EPS'] = (h['Demanda Mensual'] - h['Demanda FOMAG']).clip(lower=0)
    etiquetas ={m: etiqueta_mes(m) for m in meses + visual}
    etiquetas.update({m: f'{etiquetas[m]} (visual)' for m in visual})
    h = h.round(1).rename(columns=etiquetas).reset_index()

    zona = {b: z for z, bodegas in config.ZONAS_ABASTECIMIENTO.items() for b in bodegas}
    h['Sucursal'] = h[col_bodega].map(config.BODEGAS_ABASTECIMIENTO)
    h['Zona'] = h[col_bodega].map(zona)
    h = h.merge(info[[col_codigo, 'Descripción']], on=col_codigo, how='left')
    cols = ([col_codigo, 'Descripción', col_bodega, 'Sucursal', 'Zona'] + [etiquetas[m] for m in meses + visual] +
    ['Demanda Mensual', 'Demanda NUEVA EPS', 'Demanda FOMAG'])
    return h[cols].sort_values([col_codigo, 'Demanda Mensual'], ascending=[True, False]).reset_index(drop=True)

def hoja_zona(consumos, rep, enviado, pesos, disp, info, bodegas_zona, col_codigo='CODIGO',
              col_bodega='CODIGO BODEGA', pendientes=None, stock_puntos=None, rotacion=None):
    """Hoja de zona con la estructura de Consumos: una fila por código + punto de la zona, con los meses de consumo,
    la demanda, los pendientes, el stock del CEDI para repartir, el stock del punto, lo enviado, la necesidad,
    el sugerido y el estado."""
    llaves = [col_codigo, col_bodega]
    bodegas_zona = [str(b) for b in bodegas_zona]
    if pendientes is None:  # sin archivo de pendientes: tabla vacía, la columna sale en 0
        pendientes = pd.DataFrame(columns=llaves + ['Pendientes'])
    if stock_puntos is None:  # sin Valorizado Puntos: tabla vacía, la columna sale en 0
        stock_puntos = pd.DataFrame(columns=llaves + ['Stock_Punto'])

    # Todas las combinaciones código + punto: con consumo, con sugerido (incluye las que cubre la molécula),
    # con enviado, con necesidad o con pendientes, aunque no se les envíe nada. Las que solo tienen stock en el
    # punto (sin consumo, pendientes ni envío) no se agregan
    filas = pd.concat([consumos[llaves], rep[llaves], enviado[llaves], pesos[llaves], pendientes[llaves]],
                      ignore_index=True)
    filas = filas[filas[col_bodega].isin(bodegas_zona)].drop_duplicates().reset_index(drop=True)

    cons = consumos.drop(columns=['Descripción', 'Sucursal', 'Zona'], errors='ignore')
    cols_consumo = [c for c in cons.columns if c not in llaves]
    sug = rep.groupby(llaves, as_index=False)['Unidades'].sum().rename(columns={'Unidades': 'Sugerido'})
    env = enviado.groupby(llaves, as_index=False)['Enviado'].sum()
    pend = pendientes.groupby(llaves, as_index=False)['Pendientes'].sum()
    stk = stock_puntos.groupby(llaves, as_index=False)['Stock_Punto'].sum()
    nec = pesos.groupby(llaves, as_index=False)['Ponderado'].sum().rename(columns={'Ponderado': 'Necesidad'})

    h = (filas.merge(cons, on=llaves, how='left').merge(sug, on=llaves, how='left')
         .merge(env, on=llaves, how='left').merge(nec, on=llaves, how='left')
         .merge(pend, on=llaves, how='left').merge(stk, on=llaves, how='left'))
    h[cols_consumo] = h[cols_consumo].fillna(0)
    h['Sugerido'] = h['Sugerido'].fillna(0).astype('int64')
    h['Enviado'] = h['Enviado'].fillna(0).astype('int64')
    h['Pendientes'] = h['Pendientes'].fillna(0).astype('int64')
    h['Stock Punto'] = np.rint(pd.to_numeric(h['Stock_Punto'], errors='coerce').fillna(0)).astype('int64')
    h['Necesidad'] = np.rint(h['Necesidad'].fillna(0)).astype('int64')

    if rotacion is None:
        rotacion = pd.DataFrame(columns=llaves + ['Rotacion', 'Consumo_Dias'])
    h = h.merge(rotacion, on=llaves, how='left')
    h['Rotacion'] = h['Rotacion'].fillna('B')
    # Consumo de los días de su rotación (el de un mes si son 30): con ese se separa lo sugerido de lo pendiente
    h['Consumo_Dias'] = pd.to_numeric(h['Consumo_Dias']).fillna(h['Demanda Mensual'])

    zona = {b: z for z, bodegas in config.ZONAS_ABASTECIMIENTO.items() for b in bodegas}
    h['Sucursal'] = h[col_bodega].map(config.BODEGAS_ABASTECIMIENTO)
    h['Zona'] = h[col_bodega].map(zona)

    # Stock del CEDI que quedó para repartir después de la Reserva Comercial (se repite por código, no se suma)
    stock = disp.set_index(col_codigo)['Stock_CEDI'] - disp.set_index(col_codigo)['Reserva_Comercial']
    h['Stock CEDI'] = h[col_codigo].map(stock).fillna(0).astype('int64')

    # Se envía: hay cantidad por despachar. Sin stock: aún le falta y no hay. No se envía: lo enviado o el stock
    # del punto ya lo cubren. Sin rotación: no tiene demanda, pendientes ni envío
    cubierto = (h['Enviado'] > 0) | ((h['Stock Punto'] > 0) & ((h['Demanda Mensual'] + h['Pendientes']) > 0))
    h['Estado'] = np.where(h['Sugerido'] > 0, 'SE ENVIA',
                           np.where(h['Necesidad'] > 0, 'SIN STOCK',
                                    np.where(cubierto, 'NO SE ENVIA', 'SIN ROTACIÓN')))

    # Lo que le falta de consumo: lo enviado y el stock del punto cubren primero el consumo
    nec_consumo = np.minimum(np.rint((h['Consumo_Dias'] - h['Enviado'] - h['Stock Punto']).clip(lower=0)),
                             h['Necesidad'])
    h['Solo Pendiente'] = np.minimum(h['Pendientes'], (h['Sugerido'] - nec_consumo).clip(lower=0)).astype('int64')
    h['Solo Sugerido'] = h['Sugerido'] - h['Solo Pendiente']
    h = h.rename(columns={'Sugerido': 'Sugerido + Pendiente'})

    h['Comentario'] = np.where(h[col_codigo].isin(set(config_comun.CODIGOS_MATRIZ_RIESGO)), config_comun.TEXTO_MATRIZ, '')
    h = h.merge(info, on=col_codigo, how='left')
    info_cols = [c for c in info.columns if c != col_codigo]
    cols = ([col_codigo] + info_cols + ['Comentario', col_bodega, 'Sucursal', 'Rotacion', 'Zona'] + cols_consumo +
            ['Pendientes', 'Stock CEDI', 'Stock Punto', 'Enviado', 'Necesidad', 'Sugerido + Pendiente',
             'Solo Sugerido', 'Solo Pendiente','Estado'])
    return h[cols].sort_values([col_codigo, 'Demanda Mensual'], ascending=[True, False]).reset_index(drop=True)

def hoja_lotes(asignacion):
    """Da formato legible a la asignacion de lotes para la hoja Lotes."""
    if asignacion.empty:
        return asignacion
    h = asignacion.copy()
    h['Sucursal'] = h['CODIGO BODEGA'].map(config.BODEGAS_ABASTECIMIENTO)
    h['Vence'] = pd.to_datetime(h['Vence']).dt.strftime('%Y-%m-%d')
    cols = ['CODIGO', 'Descripcion', 'Laboratorio', 'CODIGO BODEGA', 'Sucursal',
            'Grupo', 'Lote', 'Vence', 'Unidades']
    h = h[[c for c in cols if c in h.columns]]
    return h.sort_values(['CODIGO', 'Grupo', 'Vence']).reset_index(drop=True)

def construir_reservas(disp, rep, info, col_codigo='CODIGO'):
    repartido = rep.groupby(col_codigo)['Unidades'].sum().rename('Repartido')
    r = disp.merge(repartido, on=col_codigo, how='left')
    r['Repartido'] = r['Repartido'].fillna(0).astype('int64')
    if 'Descripción' in info.columns:
        r = r.merge(info[[col_codigo, 'Descripción']], on=col_codigo, how='left')
    r['Pct_Comercial'] = (r['Pct_Comercial'] * 100).round(1)
    r = r.rename(columns={'Stock_CEDI': 'Stock CEDI', 'Pct_Comercial': '% Comercial',
                          'Reserva_Comercial': 'Reserva Comercial', 'Demanda_Mensual': 'Demanda Mensual',
                          'Demanda': 'Demanda Pendiente', 'Cubre_Molecula': 'Cubre Molecula', 'Habilitado_FOMAG': 'Habilitado FOMAG',
                          'Stock_Punto': 'Stock Puntos'})
    cols = [col_codigo, 'Descripción', 'Habilitado FOMAG', 'Stock CEDI', 'Pedir_Disp', 'Pedir_Rem',
            '% Comercial', 'Reserva Comercial', 'Demanda Mensual', 'Pendientes', 'Stock Puntos', 'Enviado',
            'Demanda Pendiente', 'Faltante', 'Cubre Molecula', 'Disponible', 'Colchon', 'Repartido']
    return r[[c for c in cols if c in r.columns]].sort_values('Stock CEDI', ascending=False)

def pintar_estado(ws):
    relleno = {e: PatternFill(fill_type='solid', start_color=c, end_color=c) for e,c in COLORES_ESTADO.items()}
    cols_estado = [c.column for c in ws[1] if str(c.value).startswith('Estado')]
    for col in cols_estado:
        for fila in range(2, ws.max_row +1):
            celda = ws.cell(row=fila, column=col)
            if celda.value in relleno:
                celda.fill = relleno[celda.value]

def poner_filtro(ws):
    """Filtro en los encabezados y encabezado fijo, para filtrar por punto, zona o código."""
    ws.auto_filter.ref = ws.dimensions
    ws.freeze_panes = 'A2'

def exportar(matriz, matriz_transito, rep, enviado, pesos, disp, info, tabla_pesos,
             reservas, asignacion, consumos, ruta, pendientes=None, stock_puntos=None, rotacion=None,
             parametros=None):

    renombres = {cod: f'{cod} - {suc}' for cod, suc in config.BODEGAS_ABASTECIMIENTO.items()}
    with pd.ExcelWriter(ruta, engine='openpyxl') as writer:
        limpiar_df(reservas).to_excel(writer, sheet_name='Reservas', index=False)
        limpiar_df(matriz).rename(columns=renombres).to_excel(writer, sheet_name='Global', index=False)
        limpiar_df(matriz_transito).rename(columns=renombres).to_excel(writer, sheet_name='Tránsito', index=False)
        for zona, bodegas in config.ZONAS_ABASTECIMIENTO.items():
            sub = limpiar_df(hoja_zona(consumos, rep, enviado, pesos, disp, info, bodegas, pendientes=pendientes,
                                     stock_puntos=stock_puntos, rotacion=rotacion,))
            sub.to_excel(writer, sheet_name=zona[:31], index=False)
            pintar_estado(writer.sheets[zona[:31]])
            poner_filtro(writer.sheets[zona[:31]])
        limpiar_df(hoja_lotes(asignacion)).to_excel(writer, sheet_name='Lotes', index=False)
        limpiar_df(consumos).to_excel(writer, sheet_name='Consumos', index=False)
        poner_filtro(writer.sheets['Consumos'])
        tabla_pesos.to_excel(writer, sheet_name='Pesos', index=False)
        if parametros is not None:
            parametros.to_excel(writer, sheet_name='Parametros', index=False)
    return ruta

# def matriz_lotes_por_zona(matriz, asignacion, bodegas_zona, col_codigo='CODIGO', col_bodega='CODIGO BODEGA'):
#     """Hoja de zona con lotes: una fila por código + lote y una columna por bodega de la zona."""
#     todas = list(config.BODEGAS_ABASTECIMIENTO.keys())
#     extras = ['Total control', 'Total Tránsito']
#     fijas = [c for c in matriz.columns if c not in todas and c not in extras]
#     cols_zona = [b for b in matriz.columns if b in set(bodegas_zona)]
#     cols_final = fijas + ['Lote', 'Vence'] + cols_zona + ['Total zona', 'Total Tránsito']
#     if asignacion.empty:
#         return pd.DataFrame(columns=cols_final)
#
#     a = asignacion[asignacion[col_bodega].isin(cols_zona)]
#     lot = a.pivot_table(index=[col_codigo, 'Lote', 'Vence'], columns=col_bodega,
#                        values='Unidades', aggfunc='sum', fill_value=0)
#     lot = lot.reindex(columns=cols_zona, fill_value=0)
#     lot['Total zona'] = lot.sum(axis=1)
#     lot = lot.reset_index()
#
#     sub = matriz[fijas + ['Total Tránsito']].merge(lot, on=col_codigo, how='inner')
#     sub = sub.sort_values([col_codigo, 'Vence', 'Lote']).reset_index(drop=True)
#
#     # Transito por código: solo en la primera fila para que la columna se pueda sumar
#     sub.loc[sub.duplicated(col_codigo), 'Total Tránsito'] = 0
#     sub['Vence'] = pd.to_datetime(sub['Vence']).dt.strftime('%Y-%m-%d')
#
#     return sub[cols_final]