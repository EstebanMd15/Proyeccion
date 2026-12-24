"""Pantalla de Indicadores: se sube la Proyeccion, se elige el mes y se ve la efectividad con su semáforo"""
import io
import uuid

import pandas as pd
from fastapi import APIRouter, Request, File, UploadFile, Form
from fastapi.responses import JSONResponse

from Scripts.comun.plantillas import templates
from Scripts.comun.respuestas import respuesta_excel
from Scripts.comun.validacion import Revision
from Scripts.indicadores import analisis, config, entradas, exportar, motor

router = APIRouter()

resultados = {}
MAX_RESULTADOS = 10    # Resultados guardados en memoria; al pasarse se descartan los más viejos


def _pct(valor, signo=False):
    if pd.isna(valor):
        return ''
    return f'{valor:+.1%}' if signo else f'{valor:.1%}'

def _titulo_mes(periodo):
    return f'{exportar.MESES[periodo.month - 1].capitalize()} {periodo.year}'

def _mes(texto):
    """El mes elegido; tiene que estar cerrado."""
    try:
        periodo = pd.Period(texto, 'M')
    except (TypeError, ValueError):
        raise ValueError('Elige el mes a evaluar.')
    if periodo > entradas.mes_evaluado():
        raise ValueError(f'{_titulo_mes(periodo)} todavía no ha cerrado: elige un mes cerrado.')
    return periodo

def _fila(f):
    """Una fila del resumen del motor, lista para mostrar."""
    return {
        'agrupacion': f['Agrupacion'], 'canal': f['Canal'], 'categoria': f['Categoria ABC'],
        'tecnologias': f"{int(f['Tecnologias']):,}",
        'efectividad': _pct(f['Efectividad_Valor']), 'nivel_efectividad': f['Nivel_Efectividad_Valor'],
        'cobertura': _pct(f['Cobertura_Valor']), 'nivel_cobertura': f['Nivel_Cobertura_Valor'],
        'sesgo': _pct(f['Sesgo_Valor'], signo=True),
        'numerador': f"{f['Real_Valor'] - f['Error_Valor']:,.0f}", 'denominador': f"{f['Real_Valor']:,.0f}",
        'cubierto': f"{f['Cubierto_Valor']:,.0f}",   # numerador de la cobertura; el denominador es el mismo Real
        'efectividad_und': _pct(f['Efectividad_Unidades']), 'nivel_efectividad_und': f['Nivel_Efectividad_Unidades'],
        'cobertura_und': _pct(f['Cobertura_Unidades']), 'nivel_cobertura_und': f['Nivel_Cobertura_Unidades'],
        'sesgo_und': _pct(f['Sesgo_Unidades'], signo=True),
        'numerador_und': f"{f['Real'] - f['Error_Unidades']:,.0f}", 'denominador_und': f"{f['Real']:,.0f}",
        'cubierto_und': f"{f['Cubierto']:,.0f}",
    }

def _orden_categoria(fila):
    """Dentro de cada canal: A, M, B y después las demás (Sin categoría)."""
    orden = exportar.ORDEN_CATEGORIAS
    categoria = fila['categoria']
    return (list(exportar.HOJAS).index(fila['canal']),
            orden.index(categoria) if categoria in orden else len(orden), categoria)

def _top(top):
    """Las listas del Top, una por canal y dirección, listas para mostrar."""
    bloques = []
    for (canal, direccion), b in top.groupby(['Canal', 'Direccion'], sort=False):
        bloques.append({'canal': canal, 'direccion': direccion, 'titulo': exportar.TITULO_DIRECCION[direccion],
                        'filas': [{'puesto': f['Puesto'], 'codigo': f['Codigo'], 'nombre': f['Nombre'],
                                   'categoria': f['Categoria ABC'], 'situacion': f['Situacion'],
                                   'proyectado': f"{f['Proyectado']:,.0f}", 'real': f"{f['Real']:,.0f}",
                                   'diferencia': f"{f['Diferencia']:,.0f}", 'error': f"{f['Error_Valor']:,.0f}",
                                   'efectividad': _pct(f['Efectividad']), 'accion': f['Accion']}
                                  for f in b.to_dict('records')]})
    return bloques


def _contexto(periodo, resumen, detalle, excluidas, oportunidades):
    filas = [_fila(f) for f in resumen.to_dict('records')]
    situaciones = detalle.groupby(['Canal', 'Situacion'], sort=False).agg(
        Tecnologias=('Codigo', 'size'), Proyectado=('Proyectado', 'sum'), Real=('Real', 'sum'),
        Error=('Error_Unidades', 'sum'), Proyectado_Valor=('Proyectado_Valor', 'sum'),
        Real_Valor=('Real_Valor', 'sum'), Error_Valor=('Error_Valor', 'sum')).reset_index()
    return {
        'titulo_mes': _titulo_mes(periodo),
        'meta': f'{config.META_DESEADO:.0%}', 'tolerancia': f'{config.META_REVISAR:.0%}',
        'tarjetas': [f for f in filas if f['agrupacion'] != 'Categoría'],
        'categorias': sorted((f for f in filas if f['agrupacion'] == 'Categoría'), key=_orden_categoria),
        'situaciones': [{'canal': s['Canal'], 'situacion': s['Situacion'], 'tecnologias': f"{s['Tecnologias']:,}",
                         'proyectado_und': f"{s['Proyectado']:,.0f}", 'real_und': f"{s['Real']:,.0f}",
                         'error_und': f"{s['Error']:,.0f}", 'proyectado': f"{s['Proyectado_Valor']:,.0f}",
                         'real': f"{s['Real_Valor']:,.0f}", 'error': f"{s['Error_Valor']:,.0f}"}
                        for s in situaciones.to_dict('records')],
        'excluidas': [{'canal': e['Canal'], 'motivo': e['Excluida'], 'filas': f"{int(e['Filas']):,}",
                       'unidades': f"{e['Real_Unidades']:,.0f}"} for e in excluidas.to_dict('records')],
        'n_top': config.N_TOP,
        'top': _top(analisis.top(detalle)),
        'oportunidades': oportunidades.to_dict('records'),
    }

@router.get('/indicadores')
def indicadores_pagina(request: Request):
    return templates.TemplateResponse(request, 'indicadores.html', {
        'seccion': 'compras', 'mes': str(entradas.mes_evaluado())
    })

@router.post('/compras/indicadores')
def indicadores_calcular(proyeccion: UploadFile | None = File(None),
                         mes: str | None = Form(None)):
    if proyeccion is None or not proyeccion.filename:
        return JSONResponse({'error': 'Falta la Proyección.'}, status_code=400)
    try:
        periodo = _mes(mes)
        r = Revision()
        proy = r.leer('Proyección', entradas.leer_proyeccion, proyeccion.file, columnas=config.COLS_PROYECCION)
        r.terminar()
        real_disp, real_dist, excluidas = entradas.real_del_mes(periodo)
        detalle, resumen, moleculas = motor.evaluar(proy, real_disp, real_dist)
        oportunidades = analisis.oportunidades(detalle, resumen, moleculas, excluidas)
        buffer = io.BytesIO()
        exportar.exportar(detalle, moleculas, periodo, buffer, oportunidades=oportunidades)
    except ValueError as e:
        return JSONResponse({'error': str(e)}, status_code=400)
    except Exception as e:
        return JSONResponse({'error': 'No se pudo calcular el indicador. Revisa que el archivo sea la Proyección. '
                                      '(' + str(e) + ')'}, status_code=400)

    id_resultado = uuid.uuid4().hex
    resultados[id_resultado] = {'excel': buffer.getvalue(), 'nombre': exportar.nombre_archivo(periodo),
                                'contexto': _contexto(periodo, resumen, detalle, excluidas, oportunidades)}
    while len(resultados) > MAX_RESULTADOS:  # no dejar crecer la memoria: se van los más viejos
        resultados.pop(next(iter(resultados)))
    return JSONResponse({'id': id_resultado})


@router.get('/indicadores/resultado/{id_resultado}')
def indicadores_resultado(request: Request, id_resultado: str):
    data = resultados.get(id_resultado)
    if data is None:
        return templates.TemplateResponse(request, 'indicadores.html', {
            'seccion': 'compras', 'mes': str(entradas.mes_evaluado()),
            'error': 'Ese resultado ya no está disponible (se reinició el servidor). Calcula el indicador de nuevo.'})
    return templates.TemplateResponse(request, 'indicadores_resultado.html', {
        'seccion': 'compras', 'id': id_resultado, **data['contexto']})


@router.get('/indicadores/descargar/{id_resultado}')
def indicadores_descargar(id_resultado: str):
    data = resultados.get(id_resultado)
    if data is None:
        return JSONResponse({'error': 'Archivo no disponible. Calcula el indicador de nuevo.'}, status_code=404)
    return respuesta_excel(io.BytesIO(data['excel']), data['nombre'])