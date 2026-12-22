"""Excel del indicador de efectividad: Resumen, Detalle por canal y Resumen por molécula con fórmulas vivas;
Top por error en unidades y Oportunidades de mejora."""
import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from Scripts.comun.excel import limpiar_df
from Scripts.indicadores import analisis, config, motor

MESES = ['ENERO', 'FEBRERO', 'MARZO', 'ABRIL', 'MAYO', 'JUNIO', 'JULIO', 'AGOSTO', 'SEPTIEMBRE', 'OCTUBRE',
         'NOVIEMBRE', 'DICIEMBRE']
HOJAS = {'Dispensación': 'Detalle_Dispensacion', 'Distribución': 'Detalle_Distribucion'}
ORDEN_CATEGORIAS = ['A', 'M', 'B']
FUENTE = Font(name='Calibri', size=12, color='000000')
NEGRITA = Font(name='Calibri', size=12, color='000000', bold=True)
ENCABEZADO = PatternFill('solid', fgColor='D9EAD3')
AMARILLO = PatternFill('solid', fgColor='FFFF00')
SEMAFORO = {'Deseado': 'C6EFCE', 'Revisar': 'FFEB9C', 'Alarma': 'FFC7CE'}
META, TOLERANCIA = 'Resumen!$B$3', 'Resumen!$B$4'   # celdas amarillas: si se cambian, todo se recalcula
FILA_TITULOS = 6                                     # en el Resumen, la tabla empieza debajo de las metas
PORCENTAJE, ENTERO, PESOS = '0.0%', '#,##0', '#,##0.00'


def nombre_archivo(mes):
    return f'Efectividad_Proyeccion_{MESES[mes.month - 1]}{mes.year}.xlsx'


def _nivel(celda):
    return (f'=IF({celda}="","No aplica",IF({celda}>={META},"Deseado",'
            f'IF({celda}>={TOLERANCIA},"Revisar","Alarma")))')


# Detalle: (título, columna del detalle o fórmula con {r} = fila, formato). Las letras de las fórmulas
# son las de esta lista: E Proyectado, F Real, I Efectividad, J Cobertura, N Costo.
COLS_DETALLE = [
    ('Código', 'Codigo', None),
    ('Nombre', 'Nombre', None),
    ('Molécula', 'Codigo_Molecula', None),
    ('Categoría ABC', 'Categoria ABC', None),
    ('Proyectado', 'Proyectado', ENTERO),
    ('Real', 'Real', ENTERO),
    ('Entregado', 'Entregado', ENTERO),
    ('Desviación %', '=IF(F{r}>0,(E{r}-F{r})/F{r},"")', PORCENTAJE),
    ('Efectividad %', '=IF(F{r}>0,MAX(0,1-ABS(E{r}-F{r})/F{r}),"")', PORCENTAJE),
    ('Cobertura %', '=IF(F{r}>0,MIN(1,E{r}/F{r}),"")', PORCENTAJE),
    ('Nivel Efectividad', _nivel('I{r}'), None),
    ('Nivel Cobertura', _nivel('J{r}'), None),
    ('Situación', 'Situacion', None),
    ('Costo', 'Costo', PESOS),
    ('Proyectado $', '=E{r}*N{r}', ENTERO),
    ('Real $', '=F{r}*N{r}', ENTERO),
    ('Cubierto $', '=MIN(E{r},F{r})*N{r}', ENTERO),
    ('Error $', '=ABS(E{r}-F{r})*N{r}', ENTERO),
    ('Sobreproyectado $', '=MAX(E{r}-F{r},0)*N{r}', ENTERO),
    ('Cubierto und', '=MIN(E{r},F{r})', ENTERO),
    ('Error und', '=ABS(E{r}-F{r})', ENTERO),
    ('Categoría Medicamento', 'Categoria Medicamento', None),
    ('Acción sugerida', 'Accion', None),
]
LETRA = {titulo: get_column_letter(i) for i, (titulo, _, _) in enumerate(COLS_DETALLE, start=1)}

# Resumen: (título, suma de una columna del Detalle o fórmula con {r}, formato).
COLS_RESUMEN = [
    ('Tecnologías', 'contar', ENTERO),                                   # D
    # Indicador oficial: en unidades
    ('Proyectado und', 'Proyectado', ENTERO),                            # E
    ('Real und (Denominador)', 'Real', ENTERO),                          # F
    ('Error und', 'Error und', ENTERO),                                  # G
    ('Bien proyectado und (Numerador)', '=F{r}-G{r}', ENTERO),           # H
    ('Efectividad und', '=IF(F{r}>0,H{r}/F{r},"")', PORCENTAJE),         # I
    ('Nivel Efectividad und', _nivel('I{r}'), None),                     # J
    ('Cubierto und', 'Cubierto und', ENTERO),                            # K
    ('Cobertura und', '=IF(F{r}>0,K{r}/F{r},"")', PORCENTAJE),           # L
    ('Nivel Cobertura und', _nivel('L{r}'), None),                       # M
    ('Sesgo und', '=IF(F{r}>0,E{r}/F{r}-1,"")', PORCENTAJE),             # N
    # Referencia: en valor
    ('Proyectado $', 'Proyectado $', ENTERO),                            # O
    ('Real $ (Denominador)', 'Real $', ENTERO),                          # P
    ('Error $', 'Error $', ENTERO),                                      # Q
    ('Bien proyectado $ (Numerador)', '=P{r}-Q{r}', ENTERO),             # R
    ('Efectividad $', '=IF(P{r}>0,R{r}/P{r},"")', PORCENTAJE),           # S
    ('Nivel Efectividad $', _nivel('S{r}'), None),                       # T
    ('Cubierto $', 'Cubierto $', ENTERO),                                # U
    ('Cobertura $', '=IF(P{r}>0,U{r}/P{r},"")', PORCENTAJE),             # V
    ('Nivel Cobertura $', _nivel('V{r}'), None),                         # W
    ('Sesgo $', '=IF(P{r}>0,O{r}/P{r}-1,"")', PORCENTAJE),               # X
]


def _suma(campo, hojas, r, por_categoria):
    """Fórmula que suma (o cuenta) una columna del Detalle; por categoría usa la celda C de la fila."""
    partes = []
    for h in hojas:
        if campo == 'contar':
            partes.append(f"COUNTIF('{h}'!D:D,$C{r})" if por_categoria else f"(COUNTA('{h}'!A:A)-1)")
        else:
            col = LETRA[campo]
            partes.append(f"SUMIFS('{h}'!{col}:{col},'{h}'!D:D,$C{r})" if por_categoria
                          else f"SUM('{h}'!{col}:{col})")
    return '=' + '+'.join(partes)


def _celda(ws, fila, columna, valor, formato=None):
    c = ws.cell(row=fila, column=columna, value=valor)
    c.font = FUENTE
    if formato:
        c.number_format = formato
    return c


def _titulos(ws, fila, titulos):
    for col, titulo in enumerate(titulos, start=1):
        c = _celda(ws, fila, col, titulo)
        c.font, c.fill = NEGRITA, ENCABEZADO
        ws.column_dimensions[get_column_letter(col)].width = max(12, len(titulo) + 2)


def _semaforo(ws, columnas, desde, hasta):
    for col in columnas:
        rango = f'{col}{desde}:{col}{hasta}'
        for texto, color in SEMAFORO.items():
            ws.conditional_formatting.add(rango, CellIsRule(operator='equal', formula=[f'"{texto}"'],
                                                            fill=PatternFill('solid', fgColor=color)))


def hoja_detalle(wb, detalle, canal):
    ws = wb.create_sheet(HOJAS[canal])
    _titulos(ws, 1, [t for t, _, _ in COLS_DETALLE])
    d = limpiar_df(detalle[detalle['Canal'] == canal])   # ya viene ordenado por error en unidades
    for r, fila in enumerate(d.to_dict('records'), start=2):
        for col, (_, origen, formato) in enumerate(COLS_DETALLE, start=1):
            valor = origen.format(r=r) if origen.startswith('=') else fila[origen]
            _celda(ws, r, col, valor, formato)
    _semaforo(ws, [LETRA['Nivel Efectividad'], LETRA['Nivel Cobertura']], 2, ws.max_row)
    ws.column_dimensions[LETRA['Acción sugerida']].width = 70
    ws.auto_filter.ref = ws.dimensions
    ws.freeze_panes = 'B2'


def hoja_resumen(wb, detalle, mes):
    ws = wb.active
    ws.title = 'Resumen'
    _celda(ws, 1, 1, f'Efectividad de la Proyección - {MESES[mes.month - 1]} {mes.year}').font = NEGRITA
    for fila, (texto, valor) in enumerate([('Meta (Deseado)', config.META_DESEADO),
                                           ('Tolerancia (Revisar)', config.META_REVISAR)], start=3):
        _celda(ws, fila, 1, texto)
        _celda(ws, fila, 2, valor, PORCENTAJE).fill = AMARILLO
    _titulos(ws, FILA_TITULOS, ['Agrupación', 'Canal', 'Categoría ABC'] + [t for t, _, _ in COLS_RESUMEN])

    grupos = [('Global', 'Todos', 'Todas', list(HOJAS.values()), False)]
    for canal, hoja in HOJAS.items():
        grupos.append(('Canal', canal, 'Todas', [hoja], False))
        presentes = set(detalle.loc[detalle['Canal'] == canal, 'Categoria ABC'])
        orden = [c for c in ORDEN_CATEGORIAS if c in presentes] + sorted(presentes - set(ORDEN_CATEGORIAS))
        grupos += [('Categoría', canal, cat, [hoja], True) for cat in orden]

    for r, (agrupacion, canal, categoria, hojas, por_categoria) in enumerate(grupos, start=FILA_TITULOS + 1):
        for col, valor in enumerate([agrupacion, canal, categoria], start=1):
            _celda(ws, r, col, valor)
        for col, (_, origen, formato) in enumerate(COLS_RESUMEN, start=4):
            valor = origen.format(r=r) if origen.startswith('=') else _suma(origen, hojas, r, por_categoria)
            _celda(ws, r, col, valor, formato)
    niveles = [get_column_letter(i) for i, (t, _, _) in enumerate(COLS_RESUMEN, start=4) if t.startswith('Nivel')]
    _semaforo(ws, niveles, FILA_TITULOS + 1, ws.max_row)
    ws.column_dimensions['A'].width = 24
    ws.freeze_panes = f'D{FILA_TITULOS + 1}'


def hoja_moleculas(wb, moleculas):
    ws = wb.create_sheet('Resumen_Molecula')
    _titulos(ws, 1, ['Canal', 'Molécula', 'Tecnologías', 'Proyectado $', 'Real $', 'Efectividad $',
                     'Cobertura $', 'Nivel Efectividad'])
    pv, rv, mol = LETRA['Proyectado $'], LETRA['Real $'], LETRA['Molécula']
    for r, fila in enumerate(limpiar_df(moleculas).to_dict('records'), start=2):
        h = HOJAS[fila['Canal']]
        valores = [fila['Canal'], fila['Codigo_Molecula'],
                   f"=COUNTIF('{h}'!{mol}:{mol},$B{r})",
                   f"=SUMIFS('{h}'!{pv}:{pv},'{h}'!{mol}:{mol},$B{r})",
                   f"=SUMIFS('{h}'!{rv}:{rv},'{h}'!{mol}:{mol},$B{r})",
                   f'=IF(E{r}>0,MAX(0,1-ABS(D{r}-E{r})/E{r}),"")',
                   f'=IF(E{r}>0,MIN(1,D{r}/E{r}),"")',
                   _nivel(f'F{r}')]
        formatos = [None, None, ENTERO, ENTERO, ENTERO, PORCENTAJE, PORCENTAJE, None]
        for col, (valor, formato) in enumerate(zip(valores, formatos), start=1):
            _celda(ws, r, col, valor, formato)
    _semaforo(ws, ['H'], 2, ws.max_row)
    ws.auto_filter.ref = ws.dimensions
    ws.freeze_panes = 'A2'


TITULO_DIRECCION = {analisis.POR_ENCIMA: 'Por encima: se proyectó de más (Diferencia = Proyectado - Real)',
                    analisis.POR_DEBAJO: 'Por debajo: se proyectó de menos (Diferencia = Real - Proyectado)'}
COLS_TOP = [('Puesto', 'Puesto', None, 8), ('Código', 'Codigo', None, 12), ('Nombre', 'Nombre', None, 45),
            ('Molécula', 'Codigo_Molecula', None, 12), ('Categoría ABC', 'Categoria ABC', None, 15),
            ('Situación', 'Situacion', None, 26), ('Proyectado', 'Proyectado', ENTERO, 13),
            ('Real', 'Real', ENTERO, 13), ('Diferencia und', 'Diferencia', ENTERO, 16),
            ('Error $', 'Error_Valor', ENTERO, 16), ('Efectividad %', 'Efectividad', PORCENTAJE, 15),
            ('Acción sugerida', 'Accion', None, 90)]
COLS_OPORTUNIDADES = [('Canal', 'Canal', 15), ('Dato', 'Dato', 70), ('Interpretación', 'Interpretacion', 45),
                      ('Acción', 'Accion', 70), ('Responsable', 'Responsable', 15)]
AJUSTAR = Alignment(wrap_text=True, vertical='top')


def _valor(v):
    """openpyxl no sabe escribir NaN: la celda queda vacía."""
    return None if isinstance(v, float) and pd.isna(v) else v


def hoja_top(wb, top):
    """Por canal, la lista de los que más se pasaron y la de los que más faltaron, en unidades."""
    ws = wb.create_sheet(f'Top_{config.N_TOP}')
    for col, (_, _, _, ancho) in enumerate(COLS_TOP, start=1):
        ws.column_dimensions[get_column_letter(col)].width = ancho
    r = 1
    for (canal, direccion), b in limpiar_df(top).groupby(['Canal', 'Direccion'], sort=False):
        _celda(ws, r, 1, f'{canal} · {TITULO_DIRECCION[direccion]}').font = NEGRITA
        r += 1
        for col, (titulo, _, _, _) in enumerate(COLS_TOP, start=1):
            c = _celda(ws, r, col, titulo)
            c.font, c.fill = NEGRITA, ENCABEZADO
        for fila in b.to_dict('records'):
            r += 1
            for col, (_, origen, formato, _) in enumerate(COLS_TOP, start=1):
                _celda(ws, r, col, _valor(fila[origen]), formato)
        r += 2


def hoja_oportunidades(wb, oportunidades):
    ws = wb.create_sheet('Oportunidades')
    for col, (titulo, _, ancho) in enumerate(COLS_OPORTUNIDADES, start=1):
        c = _celda(ws, 1, col, titulo)
        c.font, c.fill = NEGRITA, ENCABEZADO
        ws.column_dimensions[get_column_letter(col)].width = ancho
    for r, fila in enumerate(oportunidades.to_dict('records'), start=2):
        for col, (_, origen, _) in enumerate(COLS_OPORTUNIDADES, start=1):
            _celda(ws, r, col, fila[origen]).alignment = AJUSTAR
    ws.freeze_panes = 'A2'


def exportar(detalle, moleculas, mes, destino, oportunidades=None):
    """Escribe el Excel en destino (ruta o BytesIO). Las fórmulas se calculan al abrirlo en Excel.
    Sin oportunidades, las calcula sin lo excluido del real (no sabría si hubo documentos AA)."""
    if oportunidades is None:
        oportunidades = analisis.oportunidades(detalle, motor.resumen(detalle), moleculas)
    wb = Workbook()
    hoja_resumen(wb, detalle, mes)
    for canal in HOJAS:
        hoja_detalle(wb, detalle, canal)
    hoja_moleculas(wb, moleculas)
    hoja_top(wb, analisis.top(detalle))
    hoja_oportunidades(wb, oportunidades)
    wb.save(destino)
    return destino
