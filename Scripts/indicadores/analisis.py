"""Top por error en unidades y oportunidades de mejora (dato -> interpretación -> acción -> responsable)."""
import pandas as pd

from Scripts.indicadores import config, motor

POR_ENCIMA = 'Por encima'
POR_DEBAJO = 'Por debajo'
CATEGORIAS = ['A', 'M', 'B']
COLS_TOP = ['Canal', 'Direccion', 'Puesto', 'Codigo', 'Nombre', 'Codigo_Molecula', 'Categoria ABC', 'Situacion',
            'Proyectado', 'Real', 'Diferencia', 'Error_Valor', 'Efectividad', 'Accion']
COLS_OPORTUNIDADES = ['Canal', 'Dato', 'Interpretacion', 'Accion', 'Responsable']


def top(detalle, n=config.N_TOP):
    """Por canal, los n códigos con más diferencia en unidades por encima (se proyectó de más) y por debajo.
    Si empatan, primero el de más error en $."""
    bloques = []
    for canal, d in detalle.groupby('Canal', sort=False):
        for direccion, mascara, diferencia in (
                (POR_ENCIMA, d['Proyectado'] > d['Real'], d['Proyectado'] - d['Real']),
                (POR_DEBAJO, d['Proyectado'] < d['Real'], d['Real'] - d['Proyectado'])):
            b = d[mascara].assign(Direccion=direccion, Diferencia=diferencia[mascara])
            b = b.sort_values(['Diferencia', 'Error_Valor'], ascending=False).head(n)
            bloques.append(b.assign(Puesto=range(1, len(b) + 1)))
    if not bloques:
        return pd.DataFrame(columns=COLS_TOP)
    return pd.concat(bloques, ignore_index=True)[COLS_TOP]


def _und(x):
    return f'{x:,.0f}'


def _cuantos(n, singular, plural):
    return f'{n:,} {singular if n == 1 else plural}'


def _pct(x, signo=False):
    return f'{x:+.1%}' if signo else f'{x:.1%}'


def _parte(x):
    """Una parte del total: con dos decimales si es menor al 1 % (si no, 0,05 % saldría 0.0%)."""
    return f'{x:.2%}' if x < 0.01 else f'{x:.1%}'


def oportunidades(detalle, resumen, moleculas, excluidas=None):
    """Oportunidades de mejora por patrón, en cada canal. Los umbrales y el responsable están en config."""
    filas = []

    def agregar(canal, dato, interpretacion, accion):
        filas.append({'Canal': canal, 'Dato': dato, 'Interpretacion': interpretacion, 'Accion': accion,
                      'Responsable': config.RESPONSABLE})

    for canal, d in detalle.groupby('Canal', sort=False):
        # 1. Categoría A/M/B que se proyecta de más o de menos
        cats = resumen[(resumen['Agrupacion'] == 'Categoría') & (resumen['Canal'] == canal)]
        for cat in CATEGORIAS:
            f = cats[cats['Categoria ABC'] == cat]
            if f.empty or pd.isna(f.iloc[0]['Sesgo_Unidades']):
                continue
            f = f.iloc[0]
            dato = (f"Categoría {cat}: sesgo {_pct(f['Sesgo_Unidades'], signo=True)} en unidades "
                    f"(proyectado {_und(f['Proyectado'])} und contra real {_und(f['Real'])} und; "
                    f"efectividad {_pct(f['Efectividad_Unidades'])}).")
            if f['Sesgo_Unidades'] > config.UMBRAL_SESGO:
                agregar(canal, dato, f'La categoría {cat} se proyecta de más.',
                        f'Revisar cómo se estima la demanda de la categoría {cat} (meses de consumo y tendencia) '
                        'y depurar los códigos sin movimiento.')
            elif f['Sesgo_Unidades'] < -config.UMBRAL_SESGO:
                agregar(canal, dato, f'La categoría {cat} se proyecta de menos.',
                        f'Revisar el crecimiento de la demanda y los pendientes de la categoría {cat}.')

        # 2. Proyectadas sin demanda
        s = d[d['Situacion'] == motor.SIN_DEMANDA]
        if len(s):
            agregar(canal, f"{_cuantos(len(s), 'código proyectado', 'códigos proyectados')} sin demanda: "
                           f"{_und(s['Proyectado'].sum())} und "
                           f"({_parte(s['Proyectado'].sum() / d['Proyectado'].sum())} de lo proyectado).",
                    'Se proyectaron códigos que nadie pidió en el mes.',
                    'Revisar si siguen activos o si su demanda pasó a otro código de la molécula; '
                    'depurarlos de la Proyección.')

        # 3. Demandadas sin proyección
        s = d[d['Situacion'] == motor.SIN_PROYECCION]
        if len(s):
            agregar(canal, f"{_cuantos(len(s), 'código demandado', 'códigos demandados')} sin proyección: "
                           f"{_und(s['Real'].sum())} und "
                           f"({_parte(s['Real'].sum() / d['Real'].sum())} del real).",
                    'Códigos nuevos o sin historia que la Proyección no tuvo en cuenta.',
                    config.ACCION_SIN_PROYECCION)

        # 4. Error concentrado en pocos códigos
        error = d['Error_Unidades']
        if len(d) > config.N_TOP and error.sum() > 0:
            parte = error.nlargest(config.N_TOP).sum() / error.sum()
            if parte >= config.UMBRAL_CONCENTRACION:
                agregar(canal, f'Los {config.N_TOP} códigos con más error explican el {_pct(parte)} del error '
                               f'en unidades ({len(d):,} códigos en total).',
                        'El error está concentrado en pocos códigos.',
                        f'Corregir primero los códigos del Top {config.N_TOP} de {canal}.')

        # 5. Moléculas bien proyectadas en conjunto, con códigos en Alarma: sustitución entre códigos
        m = moleculas[(moleculas['Canal'] == canal) & moleculas['Nivel_Molecula'].isin(['Deseado', 'Revisar'])]
        en_alarma = set(d.loc[d['Nivel_Efectividad'] == 'Alarma', 'Codigo_Molecula'])
        n = int(m['Codigo_Molecula'].isin(en_alarma).sum())
        if n:
            agregar(canal, f"{_cuantos(n, 'molécula tiene', 'moléculas tienen')} efectividad de "
                           f'{config.META_REVISAR:.0%} o más en valor, pero códigos en Alarma.',
                    'La demanda se mueve entre códigos de la misma molécula (sustitución).',
                    'Proyectar esas moléculas en conjunto o revisar la sustitución entre sus códigos '
                    '(ver Resumen_Molecula).')

        # 6. Documentos AA (redispensación) en el mes
        if excluidas is not None and len(excluidas):
            aa = excluidas[(excluidas['Canal'] == canal) & (excluidas['Excluida'] == config.SUFIJO_EXCLUIDO)]
            if len(aa):
                agregar(canal, f"{int(aa['Filas'].sum()):,} filas y {_und(aa['Real_Unidades'].sum())} und de "
                               'documentos AA (redispensación) en el mes.',
                        'Se excluyen del real; si la Proyección los contó como consumo, su demanda queda inflada.',
                        'Revisar que el consumo con que se genera la Proyección excluya los documentos AA.')
    return pd.DataFrame(filas, columns=COLS_OPORTUNIDADES)
