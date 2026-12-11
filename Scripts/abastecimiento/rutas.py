import io
import pandas as pd
from datetime import date

from fastapi import APIRouter, Request, File, UploadFile, Form
from fastapi.responses import JSONResponse

from Scripts.comun.respuestas import respuesta_excel_df, respuesta_excel
from Scripts.comun.lectura import leer_csv_pipe, leer_con_encabezado
from Scripts.comun.maestro import medicamentos_comerciales, codigos_fomag_desde_archivo
from Scripts.abastecimiento import motor, entradas
from Scripts.comun.plantillas import templates
from Scripts.comun import db

router = APIRouter()

@router.post("/abastecimiento/reparto")
def abastecimiento_reparto(
        consumo: UploadFile | None = File(None),
        cedi: UploadFile | None = File(None),
        proyeccion: UploadFile | None = File(None),
        transito: UploadFile | None = File(None),
        maestro: UploadFile | None = File(None),
        cto_fomag: UploadFile | None = File(None),
        recibidos: UploadFile | None = File(None),
        pendientes: UploadFile | None = File(None),
        valorizado_puntos: UploadFile | None = File(None),
        dias_a: int = Form(30),
        dias_m: int = Form(30),
        dias_b: int = Form(30),):

    faltantes = [n for n, f in {"consumo": consumo, "cedi": cedi, "proyeccion": proyeccion,
                                "transito": transito, "maestro": maestro, 'cto_fomag': cto_fomag}.items()
                 if f is None or not f.filename]
    if faltantes:
        return JSONResponse({"error": "Faltan archivos: " + ", ".join(faltantes)}, status_code=400)
    try:
        df_consumo = pd.read_excel(consumo.file)
        df_cedi = leer_con_encabezado(cedi.file, 'Codigo Articulo')
        df_todo = pd.read_excel(proyeccion.file, sheet_name='Todo REST CEDI', skiprows=1)
        # Días de lead time + seguridad con los que se calculó la proyección (hoja Parametros)
        proyeccion.file.seek(0)
        if 'Parametros' not in pd.ExcelFile(proyeccion.file).sheet_names:
            raise ValueError("La Proyección no trae la hoja Parametros; genérala de nuevo desde el módulo de Proyección")
        proyeccion.file.seek(0)
        dias_guarda = entradas.dias_guarda_desde_proyeccion(
            pd.read_excel(proyeccion.file, sheet_name='Parametros', header=None))
        df_transito = leer_con_encabezado(transito.file, 'Codigo')
        df_maestro = leer_con_encabezado(maestro.file, 'Codigo')
        df_fomag = leer_csv_pipe(cto_fomag.file, 'Código Articulo', cols=['Nro. Contrato',
                                                                          'Código Articulo', 'Estado Referencia', 'Codigo Padre', 'Código Cum.1'])
        comerciales = medicamentos_comerciales(df_maestro)
        mol_map = entradas.molecula_por_codigo(df_todo)
        stock_cedi = entradas.stock_cedi_desde_archivo(df_cedi)
        pedidos = entradas.pedidos_canal_desde_proyeccion(df_todo)
        codigos_fomag = codigos_fomag_desde_archivo(df_fomag, df_maestro, comerciales)
        trans = entradas.transito_desde_archivo(df_transito)
        rec = None
        if recibidos is not None and recibidos.filename:
            rec = entradas.transito_desde_archivo(leer_con_encabezado(recibidos.file, 'Codigo'), recibidos=True)
        pend = None
        if pendientes is not None and pendientes.filename:
            pend = entradas.pendientes_desde_archivo(leer_csv_pipe(pendientes.file, 'Cod. Artículo', cols=[
                'Cod. Artículo', 'Bodega', 'Npmbre EPS', 'Cant. Pendiente'
            ]))
        stk = None
        if valorizado_puntos is not None and valorizado_puntos.filename:
            stk = entradas.stock_puntos_desde_archivo(leer_con_encabezado(valorizado_puntos.file, 'Codigo Articulo'))
        info = entradas.info_producto_desde_maestro(df_maestro)
        unidades = entradas.obtener_unidades_redondeo(df_maestro)

        buffer = io.BytesIO()
        motor.generar_abastecimiento(df_consumo, stock_cedi, pedidos,
                                              codigos_fomag, trans, info, buffer, mol_map, df_cedi, comerciales,
                                              rec, unidades=unidades, pendientes=pend, stock_puntos=stk,
                                              dias_guarda=dias_guarda, dias_rotacion={'A': dias_a, 'M': dias_m, 'B': dias_b})
        buffer.seek(0)
    except Exception as e:
        return JSONResponse({"error": "No se pudo generar el reparto. Revisa que los archivos sean el Consumo, "
                                      "Valorizado CEDI, Proyección, Tránsito, Maestro, Pendientes y Contrato FOMAG. (" + str(e) + ")"},
                            status_code=400)
    return respuesta_excel(
        buffer,
        f"Abastecimiento-{date.today():%Y-%m-%d}.xlsx",
    )

@router.get("/reparto")
def reparto_pagina(request: Request):
    return templates.TemplateResponse(request, "reparto.html", {"seccion": "inventarios"})

@router.get("/abastecimiento")
def abastecimiento_pagina(request: Request):
    return templates.TemplateResponse(request, "abastecimiento_consumo.html", {"seccion": "inventarios"})

@router.get("/abastecimiento/consumo")
def abastecimiento_consumo(desde: str, hasta: str):
    df = db.consultar_abastecimiento(desde, hasta)
    return respuesta_excel_df(df, "Consumo_Abastecimiento.xlsx")