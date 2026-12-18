from fastapi import APIRouter, Request, File, UploadFile
from fastapi.responses import JSONResponse

from Scripts.comun.lectura import leer_con_encabezado, leer_csv_pipe
from Scripts.comun.respuestas import respuesta_excel
from Scripts.mejor_opcion import motor
from Scripts.comun.plantillas import templates
from Scripts.comun.maestro import medicamentos_comerciales, codigos_fomag_desde_archivo, COLS_CTO_FOMAG
from Scripts.comun.validacion import Revision

import pandas as pd
import io
from datetime import date

router = APIRouter()

# Columnas que debe traer cada archivo de Mejor Opción
COLS_MAESTRO = ['Codigo', 'Nombre', 'Cantidad Pastillas', 'Descontinuado', 'Estado Invima', 'Categoria',
                'Categoria Medicamento']
COLS_PROYECCION = ['Codigo', 'Codigo_Molecula', 'Rotacion', 'Cantidad a Pedir sin CEDI',
                   'Cant. a Pedir sin CEDI + Pend Total', 'Cantidad a Pedir + Pend Disp sin CEDI',
                   'Pedir_FOMAG_Evento sin CEDI']
COLS_LP = ['Codigo Articulo', 'Nit', 'Nombre Completo', 'Costo Negociacion', 'Plazo']

@router.post("/compras/mejor-opcion")
def mejor_opcion_generar(
        proyeccion: UploadFile | None = File(None),
        maestro: UploadFile | None = File(None),
        lp: UploadFile | None = File(None),
        cto_fomag: UploadFile | None = File(None),):

    casillas = {'Maestro': maestro, 'Proyección': proyeccion, 'Lista de Precios': lp, 'Contrato Fomag': cto_fomag}
    faltantes = [n for n,f in casillas.items() if f is None or not f.filename]
    if faltantes:
        return JSONResponse({'error': "Faltan archivos: " + ", ".join(faltantes)}, status_code=400)
    try:
        r= Revision()
        df_maestro = r.leer('Maestro', leer_con_encabezado, maestro.file, 'Codigo', columnas=COLS_MAESTRO)
        df_proyeccion = r.leer('Proyección', pd.read_excel, proyeccion.file, sheet_name='Todo REST CEDI', skiprows=1, columnas=COLS_PROYECCION)

        if df_proyeccion is not None and 'Pendientes_FOMAG'not in df_proyeccion.columns:
            r.errores.append('Proyección: es de una versión anterior (no trae Pendientes_FOMAG). Genera una proyección nueva.')

        df_cto_fomag = r.leer('Contrato Fomag', leer_csv_pipe, cto_fomag.file, 'Código Articulo', columnas=COLS_CTO_FOMAG, recortar=True)
        df_lp = r.leer('Lista de Precios', leer_con_encabezado, lp.file, 'Codigo Articulo', columnas=COLS_LP)
        r.terminar()

        comerciales = medicamentos_comerciales(df_maestro)
        codigos_fomag = codigos_fomag_desde_archivo(df_cto_fomag, df_maestro, comerciales)

        buffer = io.BytesIO()
        motor.generar_mejor_opcion(df_proyeccion, df_maestro, df_lp, codigos_fomag, buffer)
        buffer.seek(0)

    except ValueError as e:
        return JSONResponse({'error': str(e)}, status_code=400)
    except Exception as e:
        return JSONResponse({"error": "No se pudo generar el archivo 'Mejor Opción'. Revisa que los archivos sean, la proyección, "
                                      "el maestro, la lista de precio general y el contrato FOMAG. (" + str(e) + ")"}, status_code=400)
    return respuesta_excel(
        buffer,
        f"Mejor-Opcion-{date.today():%Y-%m-%d}.xlsx",
    )

@router.get("/mejor-opcion")
def mejor_opcion_pagina(request: Request):
    return templates.TemplateResponse(request, "mejor_opcion.html", {"seccion": "compras"})