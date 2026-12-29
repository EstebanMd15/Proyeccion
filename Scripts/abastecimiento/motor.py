import numpy as np
import pandas as pd

from Scripts.proyeccion.motor import ProyeccionProcessor
from Scripts.comun import config as config_comun
from Scripts.abastecimiento import config
from Scripts.abastecimiento.entradas import filtrar_fomag_sin_contrato, lotes_repartibles_desde_archivo
from Scripts.abastecimiento.exportar import construir_matriz, construir_matriz_transito, \
    enriquecer_matriz, hoja_pesos, hoja_consumos, construir_reservas, exportar





def ponderar_prescrita(df, col_periodo='PERIODO', col_codigo='CODIGO',
                       col_bodega='CODIGO BODEGA', col_cantidad='CONSUMO TOTAL',
                       codigos_fomag=None, col_cliente='SIGLA_COMERCIAL_CLIENTE',
                       sigla_fomag='FIDEICOMISOS', mes_visual=False):
    df= df.copy()

    if codigos_fomag is not None:
        df = filtrar_fomag_sin_contrato(df, codigos_fomag, col_codigo=col_codigo)

    # 1. Normalizar la bodega a texto y filtrar solo lsa activas de config
    df[col_bodega] = df[col_bodega].astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    df[col_codigo] = df[col_codigo].astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    activas = set(config.BODEGAS_ABASTECIMIENTO.keys())
    df = df[df[col_bodega].isin(activas)]

    #2. Los 3 meses (mismos que la proyeccion, si el df viene filtrado al rango)
    periodos = sorted(df[col_periodo].unique())
    if mes_visual:
        periodos = periodos[:-1]

    if len(periodos) < 3:
        raise ValueError(
            f"Se necesitan al menos 3 periodos tras apartar el mes visual; llegaron {len(periodos)}. "
            f"Genera el Consumo Abastecimiento con 4+ meses y verifica que las bodegas crucen con config."
        )
    
    mes_reciente, mes_intermedio, mes_antiguo = periodos[-1], periodos[-2], periodos[-3]

    # 2. Ponderar 50/30/20, pero agrupando por código + bodega
    llaves = [col_codigo, col_bodega]
    reciente = df[df[col_periodo]== mes_reciente].groupby(llaves)[col_cantidad].sum() * 0.50
    intermedio = df[df[col_periodo] == mes_intermedio].groupby(llaves)[col_cantidad].sum() * 0.30
    antiguo = df[df[col_periodo] == mes_antiguo].groupby(llaves)[col_cantidad].sum() * 0.20

    pond = reciente.add(intermedio, fill_value=0).add(antiguo, fill_value=0)

    pond = pond.reset_index()
    pond.rename(columns={col_cantidad: 'Ponderado'}, inplace=True)
    peso_mes = {mes_reciente: 0.50, mes_intermedio: 0.30, mes_antiguo: 0.20}
    fom = df[df[col_cliente].astype(str).str.upper().str.contains(sigla_fomag.upper(), na=False)]
    fom = fom.assign(Ponderado_Fomag=fom[col_cantidad] * fom[col_periodo].map(peso_mes))
    pond = pond.merge(fom.groupby(llaves, as_index=False)['Ponderado_Fomag'].sum(), on=llaves, how='left')
    pond['Ponderado_Fomag'] = pond['Ponderado_Fomag'].fillna(0)
    return pond

def calcular_pesos(pond, col_codigo='CODIGO'):
    pond = pond.copy()

    total_codigo = pond.groupby(col_codigo)['Ponderado'].transform('sum')
    pond['Peso'] = (pond['Ponderado'] / total_codigo).fillna(0)

    return pond

def descontar_enviado(pond, enviado, mol_map, codigos_fomag=None, comerciales=None,
                      col_codigo='CODIGO', col_bodega='CODIGO BODEGA'):
    """Demanda pendiente de cada punto = Demanda mensual - lo que ya lo cubre (Tránsito + recibido desde el
    abastecimiento 1, o Tránsito + stock del punto si se cargó el Valorizado Puntos).
    Lo que a un código le sobra en el punto se le descuenta a los otros códigos de su misma molécula, con la
    regla FOMAG: un código habilitado cubre primero la parte FOMAG y luego la de Nueva EPS; uno no habilitado
    solo cubre la de Nueva EPS; un comercial no habilitado no cubre a otros."""
    codigos_fomag = set(codigos_fomag) if codigos_fomag is not None else set()
    comerciales = set(comerciales) if comerciales is not None else set()
    llaves = [col_codigo, col_bodega]
    pond = pond.merge(enviado, on=llaves, how='outer')
    num = ['Ponderado', 'Ponderado_Fomag', 'Enviado']
    # A número siempre: si una tabla llega vacía, la columna viene como texto y las divisiones fallan
    pond[num] = pond[num].apply(pd.to_numeric, errors='coerce').fillna(0).astype(float)
    pendiente = (pond['Ponderado'] - pond['Enviado']).clip(lower=0)
    sobra = (pond['Enviado'] - pond['Ponderado']).clip(lower=0)

    # Lo que le falta a cada código, partido entre FOMAG y Nueva EPS en la misma proporción de su demanda
    pend_f = (pendiente * pond['Ponderado_Fomag'] / pond['Ponderado']).where(pond['Ponderado'] > 0, 0)
    pend_f = np.minimum(pend_f, pendiente)
    pend_o = pendiente - pend_f

    # Quién puede cubrir qué con lo que le sobra
    hab = pond[col_codigo].isin(codigos_fomag)
    no_suple = pond[col_codigo].isin(comerciales - codigos_fomag)
    sobra_hab = sobra.where(hab, 0)
    sobra_neps = sobra.where(~hab & ~no_suple, 0)

    # Totales por molécula + punto (los códigos sin molécula no cubren ni son cubiertos)
    mol = pond[col_codigo].map(mol_map)
    mol = mol.where(mol.notna() & ~mol.isin(['nan', '0', '']))
    grupo = [mol, pond[col_bodega]]
    s_hab = sobra_hab.groupby(grupo).transform('sum').fillna(0)
    s_neps = sobra_neps.groupby(grupo).transform('sum').fillna(0)
    pf = pend_f.groupby(grupo).transform('sum').fillna(0)
    po = pend_o.groupby(grupo).transform('sum').fillna(0)

    # No habilitados -> solo Nueva EPS. Habilitados -> primero FOMAG y lo que les sobre, a Nueva EPS
    cub_o1 = np.minimum(s_neps, po)
    cub_f = np.minimum(s_hab, pf)
    cub_o2 = np.minimum(s_hab - cub_f, po - cub_o1)
    f_f = (cub_f / pf).where(pf > 0, 0)
    f_o = ((cub_o1 + cub_o2) / po).where(po > 0, 0)
    pend_f = pend_f * (1 - f_f)
    pend_o = pend_o * (1 - f_o)

    pond['Ponderado_Fomag'] = pend_f
    pond['Ponderado'] = pend_f + pend_o
    return pond[pond['Ponderado'] > 0].drop(columns='Enviado').reset_index(drop=True)

def _redondear_bodegas(exacto, consumo, total, unidad, rotacion, por_blister):
    """Redondea lo que le toca a cada bodega a la unidad (blister o caja) según la rotación.
        A y M suben; B baja si va por blister, y si va por caja sube solo si lo que sobra es
        >= PORCENTAJE_ABASTECIMIENTO. Si la suma pasa del total, las bodegas de menor consumo
        que subieron vuelven a bajar hasta que alcance."""
    pct = config.PORCENTAJE_ABASTECIMIENTO
    exacto = exacto.round(6)
    piso = np.floor(exacto / unidad) * unidad
    techo = np.ceil(exacto / unidad) * unidad

    if por_blister:
        baja = piso
    else:
        baja = piso.where(exacto - piso < unidad * pct, techo)
    und = techo.where(rotacion.isin(['A', 'M']), baja)
    if und.sum() > total:
        subieron = und.index[und > piso]
        for i in consumo.loc[subieron].sort_values(kind='stable').index:
            und.loc[i] = piso.loc[i]
            if und.sum() <= total:
                break
    return und

def repartir(pesos, pedidos, col_codigo='CODIGO', unidades=None,
             rotaciones=None, col_bodega='CODIGO BODEGA'):
    """Reparte el disponible de cada código entre las bodegas según su peso. Con unidades
        ({codigo: (unidad, por_blister)}) cada bodega recibe blisters o cajas completas."""
    pesos = pesos.copy()
    pesos['Unidades'] = 0
    unidades = unidades or {}
    rotaciones = rotaciones or {}

    for codigo, grupo in pesos.groupby(col_codigo):
        total = int(pedidos.get(codigo, 0))
        if total <= 0 or grupo['Peso'].sum() == 0:
            continue # Sin pedido o sin prescripcion -> queda en 0

        exacto = grupo['Peso'] * total

        #Redondeo por blister o caja
        unidad, por_blister = unidades.get(codigo, (0, False))
        if unidad >= 2:
            rot = grupo[col_bodega].map(lambda b: str(rotaciones.get((codigo, b), 'B')).strip().upper())
            und = _redondear_bodegas(exacto, grupo['Ponderado'], total, unidad, rot, por_blister)
            pesos.loc[grupo.index, 'Unidades'] = und.astype(int).values
            continue

        piso = np.floor(exacto)
        und_sobran = int(total - piso.sum())

        #Las 'faltan' unidades van a las bodegas con mayor parte decimal
        idx_orden = (exacto - piso).sort_values(ascending=False).index
        piso.loc[idx_orden[:und_sobran]] += 1

        pesos.loc[grupo.index, 'Unidades'] = piso.astype(int).values

    return pesos

def calcular_disponible(stock_cedi, pedidos, demanda, recibido=None):
    df = pedidos.copy()

    df['Stock_CEDI'] = df['CODIGO'].map(stock_cedi).fillna(0)
    # La reserva se calcula sobre el stock que había en el momento 1 (el de hoy + lo que ya salió
    # y se recibió), para que el momento 2 no le quite a Comercial lo que ya tenía reservado.
    base = df['Stock_CEDI'] + (df['CODIGO'].map(recibido).fillna(0) if recibido is not None else 0)

    total_ped = df['Pedir_Disp'] + df['Pedir_Rem']
    df['Pct_Comercial'] = np.where(total_ped > 0, df['Pedir_Rem'] / total_ped, 0.0)
    df['Reserva_Comercial'] = np.ceil(base * df['Pct_Comercial']).astype('int64')

    total_nec = df['Nec_Disp'] + df['Nec_Rem']
    pct_nec = np.where(total_nec > 0, df['Nec_Rem'] / total_nec, 0.0)
    reserva_nec = np.ceil(np.minimum(base * pct_nec, df['Nec_Rem'])).astype('int64')
    sin_reserva = (df['Pedir_Rem'] == 0) & (df['Nec_Rem'] > 0)
    df['Pct_Comercial'] = np.where(sin_reserva, pct_nec, df['Pct_Comercial'])
    df['Reserva_Comercial'] = np.minimum(np.where(sin_reserva, reserva_nec, df['Reserva_Comercial']),
                                         df['Stock_CEDI']).astype('int64')

    remanente = df['Stock_CEDI'] - df['Reserva_Comercial']

    df['Demanda'] = np.ceil(df['CODIGO'].map(demanda).fillna(0)).astype('int64')
    df['Disponible'] = np.minimum(remanente, df['Demanda']).astype('int64')
    df['Faltante'] = df['Demanda'] - df['Disponible']
    df['Colchon'] = (remanente - df['Disponible']).astype('int64')

    return df

def cubrir_faltante_molecula(pesos, disp, mol_map, codigos_fomag, comerciales, dias_guarda=0,
                             col_codigo='CODIGO', col_bodega='CODIGO BODEGA'):
    """Los códigos con stock libre cubren la demanda que le falta a su molécula. Un código con consumo propio
    primero guarda en CEDI su consumo de los días de lead time + seguridad de la proyección (dias_guarda) y solo
    cubre con lo que le sobra de ahí. Van primero los que no tienen consumo propio y luego los que más meses de
    stock libre tienen. El faltante de FOMAG solo lo cubren códigos habilitados; los demás cubren el de Nueva EPS.
    Un medicamento COMERCIAL no habilitado no suple. Devuelve (pesos, disp)."""
    disp = disp.copy()
    disp['Cubre_Molecula'] = 0
    disp['Habilitado_FOMAG'] = np.where(disp[col_codigo].isin(codigos_fomag), 'Sí', 'No')
    mol = disp[col_codigo].map(mol_map)
    con_mol = mol.notna() & ~mol.isin(['nan', '0', ''])

    # Faltante por molécula x bodega, separado en FOMAG y el resto (dónde falta)
    tmp = pesos[[col_codigo, col_bodega, 'Ponderado', 'Ponderado_Fomag']].copy()
    d = disp.set_index(col_codigo)
    sin_cubrir = (d['Faltante'] / d['Demanda'].where(d['Demanda'] > 0)).reindex(tmp[col_codigo]).fillna(0).values
    tmp['Falta_Fomag'] = tmp['Ponderado_Fomag'] * sin_cubrir
    tmp['Falta_Otros'] = (tmp['Ponderado'] - tmp['Ponderado_Fomag']) * sin_cubrir
    tmp['MOL'] = tmp[col_codigo].map(mol_map)
    patron = (tmp[(tmp['Falta_Fomag'] + tmp['Falta_Otros']) > 0]
              .groupby(['MOL', col_bodega], as_index=False)[['Falta_Fomag', 'Falta_Otros']].sum())
    patron_por_molecula = {m: g for m, g in patron.groupby('MOL')}

    # Unidades que le faltan a cada molécula, repartidas entre FOMAG y el resto
    falta = disp[con_mol].groupby(mol[con_mol])['Faltante'].sum()
    falta_fomag, falta_otros = {}, {}
    for m, g in patron_por_molecula.items():
        total = int(falta.get(m, 0))
        otros = int(round(total * g['Falta_Otros'].sum() / (g['Falta_Fomag'].sum() + g['Falta_Otros'].sum())))
        falta_otros[m], falta_fomag[m] = otros, total - otros

    # Cada código guarda en CEDI su consumo de los días de lead time + seguridad de la proyección;
    # solo lo que le sobra de ahí puede cubrir a su molécula
    no_suplen = set(comerciales) - set(codigos_fomag)
    guarda = np.ceil(disp['Demanda_Mensual'] * dias_guarda / 30)
    disp['Colchon_Libre'] = (disp['Colchon'] - guarda).clip(lower=0).astype('int64')
    cand = disp[(disp['Colchon_Libre'] > 0) & con_mol & ~disp[col_codigo].isin(no_suplen)].copy()
    # Primero los que no tienen consumo propio (prioridad infinita); luego los que más meses de stock libre tienen
    cand['Prioridad'] = (cand['Colchon_Libre'] / cand['Demanda_Mensual'].where(cand['Demanda_Mensual'] > 0)).fillna(np.inf)
    cand = cand.sort_values(['Prioridad', 'Colchon_Libre'], ascending=False)
    filas = []
    for idx, c in cand.iterrows():
        m = mol_map.get(c[col_codigo])
        if m not in patron_por_molecula:
            continue
        g = patron_por_molecula[m]
        habilitado = c[col_codigo] in codigos_fomag
        toma_fomag = int(min(c['Colchon_Libre'], falta_fomag[m])) if habilitado else 0
        toma_otros = int(min(c['Colchon_Libre'] - toma_fomag, falta_otros[m]))
        if toma_fomag + toma_otros <= 0:
            continue
        falta_fomag[m] -= toma_fomag
        falta_otros[m] -= toma_otros

        und = pd.Series(0.0, index=g.index)
        if toma_fomag:
            und += toma_fomag * g['Falta_Fomag'] / g['Falta_Fomag'].sum()
        if toma_otros:
            und += toma_otros * g['Falta_Otros'] / g['Falta_Otros'].sum()
        necesita = g['Falta_Otros'] + (g['Falta_Fomag'] if habilitado else 0)
        nuevas = pd.DataFrame({col_codigo: c[col_codigo], col_bodega: g[col_bodega].values,
                               'Ponderado': necesita.values, 'Ponderado_Fomag': 0.0,
                               'Peso': (und / und.sum()).values})
        filas.append(nuevas[nuevas['Ponderado'] > 0])
        disp.loc[idx, 'Cubre_Molecula'] = toma_fomag + toma_otros

    if filas:
        nuevas = pd.concat(filas, ignore_index=True)
        propio = disp.set_index(col_codigo)['Disponible'] # Lo que reparte cada código para su propia demanda (no se ha sumaod lo que cubre)
        # Lo que reparte cubriendo a su molécula
        cubre = disp.set_index(col_codigo)['Cubre_Molecula']
        total = propio + cubre
        #Las filas propias de los suplentes se quedan con su parte
        es_sup = pesos[col_codigo].isin(set(nuevas[col_codigo]))
        pesos.loc[es_sup, 'Peso'] = pesos.loc[es_sup, 'Peso'] * pesos.loc[es_sup, col_codigo].map(propio / total)
        #Las filas nuevas se quedan con la otra parte (cubre / total)
        nuevas['Peso'] = nuevas['Peso'] * nuevas[col_codigo].map(cubre / total)
        # Si un suplente quedó con dos filas en el mismo punto (propia + nueva), se suman en una
        pesos = (pd.concat([pesos, nuevas], ignore_index=True).groupby([col_codigo, col_bodega], as_index=False)
                [['Ponderado', 'Ponderado_Fomag', 'Peso']].sum())
    disp['Disponible'] += disp['Cubre_Molecula']
    disp['Colchon'] -= disp['Cubre_Molecula']
    disp = disp.drop(columns='Colchon_Libre')
    return pesos, disp

def asignar_lotes(rep, lotes, grupos_distancia, col_codigo='CODIGO', col_bodega='CODIGO BODEGA'):
    """Asigna lotes a las unidades repartidas, por vencimiento (FIFO) segun
    distancia: bodegas cercanas/alta rotacion reciben los vencimientos mas
    proximos; las lejanas los mas largos. Si no alcanza el lote vendible,
    recorta (opcion B). Devuelve filas CODIGO/BODEGA/Descripcion/Laboratorio/
    Lote/Vence/Grupo/Unidades."""
    rep = rep[rep['Unidades'] > 0].copy()
    rep['Grupo'] = rep[col_bodega].map(grupos_distancia).fillna(9).astype(int)
    lotes_por_cod = {c: g for c, g in lotes.groupby(col_codigo)}

    filas = []
    for cod, grp in rep.groupby(col_codigo):
        disp = lotes_por_cod.get(cod)
        if disp is None:
            continue   # sin lote vendible -> toda esa cantidad se recorta

        # Orden de bodegas: grupo de distancia (1->4), y dentro, mayor cantidad
        # (alta rotacion) primero. Asi las cercanas toman los vencimientos cortos.
        orden = grp.sort_values(['Grupo', 'Unidades'], ascending=[True, False])
        cola = disp.sort_values('Vence').to_dict('records')   # lotes por vencimiento asc
        restante = [r['Unidades'] for r in cola]
        i = 0
        for _, b in orden.iterrows():
            falta = int(b['Unidades'])
            while falta > 0 and i < len(cola):
                if restante[i] <= 0:
                    i += 1
                    continue
                toma = min(falta, restante[i])
                filas.append({col_codigo: cod, col_bodega: b[col_bodega],
                              'Descripcion': cola[i].get('Descripcion', ''),
                              'Laboratorio': cola[i].get('Laboratorio', ''),
                              'Lote': cola[i]['Lote'], 'Vence': cola[i]['Vence'],
                              'Grupo': b['Grupo'], 'Unidades': toma})
                falta -= toma
                restante[i] -= toma
            # si falta > 0 y se acabaron los lotes, esa bodega queda recortada
    return pd.DataFrame(filas)


def generar_abastecimiento(df_prescrita,stock_cedi, pedidos,
                           codigos_fomag, transito, info,
                           ruta, mol_map, df_lotes, comerciales, recibidos=None, unidades=None,
                           pendientes=None, stock_puntos=None, dias_guarda=0, dias_rotacion=None,
                           mes_visual=None):
    if mes_visual is None:   # sin pantalla: lo de config
        mes_visual = config_comun.APARTAR_ULTIMO_MES_VISUAL

    pond = ponderar_prescrita(df_prescrita,
                              codigos_fomag=codigos_fomag, mes_visual=mes_visual)  # pesos 50/30/20 con filtro de códigos de FOMAG
    pond_consumo = pond.copy()

    dias_rotacion = dias_rotacion or {'A': 30, 'M': 30, 'B': 30}
    rotacion = rotacion_por_punto(pond)
    factor = rotacion.map(dias_rotacion) / 30
    pond[['Ponderado', 'Ponderado_Fomag']] = pond[['Ponderado', 'Ponderado_Fomag']].mul(factor, axis=0)
    rot_punto = dict(zip(zip(pond['CODIGO'],
                             pond['CODIGO BODEGA']), rotacion))
    rot_tabla = pond[['CODIGO', 'CODIGO BODEGA']].assign(Rotacion=rotacion, Consumo_Dias=pond['Ponderado'].round(1))

    if pendientes is not None:
        llaves = ['CODIGO', 'CODIGO BODEGA']
        pond = pond.merge(pendientes, on=llaves, how='outer')
        cols = ['Ponderado', 'Ponderado_Fomag', 'Pendientes', 'Pendientes_Fomag']
        pond[cols] = pond[cols].fillna(0)
        pond['Ponderado'] = pond['Ponderado'] + pond['Pendientes']
        pond['Ponderado_Fomag'] = pond['Ponderado_Fomag'] + pond['Pendientes_Fomag']
        pond = pond.drop(columns=['Pendientes', 'Pendientes_Fomag'])
    # Enviado = tránsito + recibido desde el momento 1. Con el Valorizado Puntos, lo recibido ya está dentro del
    # stock del punto, así que solo se toma el tránsito (los recibidos siguen sirviendo para la Reserva Comercial)
    sumar_recibidos = recibidos is not None and stock_puntos is None
    enviado = pd.concat([transito, recibidos]) if sumar_recibidos else transito
    enviado = enviado.groupby(['CODIGO', 'CODIGO BODEGA'], as_index=False)['Transito'].sum().rename(
        columns={'Transito': 'Enviado'})
    # Lo que ya cubre a cada punto: lo enviado + (si se cargó) el stock que tiene el punto
    if stock_puntos is not None:
        cubre = pd.concat([enviado, stock_puntos.rename(columns={'Stock_Punto': 'Enviado'})])
        cubre = cubre.groupby(['CODIGO', 'CODIGO BODEGA'], as_index=False)['Enviado'].sum()
    else:
        cubre = enviado
    pendiente = descontar_enviado(pond, cubre, mol_map, codigos_fomag, comerciales)  # lo que le falta a cada punto
    pesos = calcular_pesos(pendiente)
    demanda = pendiente.groupby('CODIGO')['Ponderado'].sum()
    recibido = recibidos.groupby('CODIGO')['Transito'].sum() if recibidos is not None else None
    disp = calcular_disponible(stock_cedi, pedidos, demanda, recibido)
    # Para mostrar en Reservas, la Demanda Mensual es solo consumo (los pendientes van en su propia columna)
    disp['Demanda_Mensual'] = np.ceil(disp['CODIGO'].map(pond_consumo.groupby('CODIGO')['Ponderado'].sum()).fillna(0)).astype(
        'int64')
    pesos, disp = cubrir_faltante_molecula(pesos, disp, mol_map, codigos_fomag, comerciales, dias_guarda=dias_guarda)

    disp['Enviado'] = disp['CODIGO'].map(enviado.groupby('CODIGO')['Enviado'].sum()).fillna(0).astype('int64')
    disp['Pendientes'] = (disp['CODIGO'].map(pendientes.groupby('CODIGO')['Pendientes'].sum()).fillna(0).astype('int64')
                          if pendientes is not None else 0)
    disp['Stock_Punto'] = (np.rint(disp['CODIGO'].map(stock_puntos.groupby('CODIGO')['Stock_Punto'].sum()).fillna(0))
                           .astype('int64') if stock_puntos is not None else 0)
    a_repartir = dict(zip(disp['CODIGO'], disp['Disponible']))
    # Redondeo por blister o caja según la rotacion de dispensacion de cada código
    if config.REDONDEO_BLISTER_ABASTECIMIENTO and unidades:

        rotaciones = rot_punto
        rep = repartir(pesos, a_repartir, unidades=unidades, rotaciones=rotaciones)
    else:
        rep = repartir(pesos, a_repartir)

    lotes = lotes_repartibles_desde_archivo(df_lotes)
    asignacion = asignar_lotes(rep, lotes, config.GRUPOS_DISTANCIA_ABASTECIMIENTO)
    rep = asignacion.groupby(['CODIGO', 'CODIGO BODEGA'], as_index=False)['Unidades'].sum()
    matriz = construir_matriz(rep)  # matriz ancha (ordenada por consumo)
    matriz_transito = construir_matriz_transito(transito, matriz, info)  # hoja Tránsito (mismo orden)
    transito_total = transito.groupby('CODIGO')['Transito'].sum()  # total en tránsito por código
    matriz = enriquecer_matriz(matriz, info, transito_total)  # + info + comentario + Total Tránsito
    tabla = hoja_pesos(pond_consumo)
    reservas = construir_reservas(disp, rep, info)
    consumos = hoja_consumos(df_prescrita, codigos_fomag, info, mes_visual=mes_visual)
    parametros = pd.DataFrame([('Fecha de generación', pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')),
                               ('Días de abastecimiento A', dias_rotacion['A']),
                               ('Días de abastecimiento M', dias_rotacion['M']),
                               ('Días de abastecimiento B', dias_rotacion['B']),
                               ('Días que guarda el CEDI (lead time + seguridad)', dias_guarda)],
                              columns=['Parámetro', 'Valor'])
    return exportar(matriz, matriz_transito, rep, enviado, pesos, disp, info, tabla, reservas, asignacion,
                    consumos, ruta, pendientes=pendientes, stock_puntos=stock_puntos, rotacion=rot_tabla,
                    parametros=parametros)

def rotacion_por_punto(pond, col_bodega='CODIGO BODEGA'):
    """Rotación A/M/B de cada código dentro de su punto: Pareto 80/95 sobre el consumo ponderado.
    Devuelve una serie alineada al índice de pond."""
    return pond.groupby(col_bodega)['Ponderado'].transform(lambda s: ProyeccionProcessor._pareto_abc(s, config.UMBRAL_A_ABASTECIMIENTO,
                                                                                                     config.UMBRAL_M_ABASTECIMIENTO,))