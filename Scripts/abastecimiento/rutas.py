import io
import pandas as pd
from datetime import date

from fastapi import APIRouter, Request, File, UploadFile, Form
from fastapi.responses import JSONResponse

from Scripts.comun.respuestas import respuesta_excel_df, respuesta_excel
from Scripts.comun.lectura import leer_csv_pipe, leer_con_encabezado
from Scripts.comun.maestro import medicamentos_comerciales, codigos_fomag_desde_archivo, COLS_CTO_FOMAG
from Scripts.abastecimiento import motor, entradas
from Scripts.comun.plantillas import templates
from Scripts.comun import db
from Scripts.comun import consumos as consumos_bd
from Scripts.comun.validacion import Revision

router = APIRouter()

# Columnas que debe traer cada archivo del Reparto
COLS_MAESTRO = ['Codigo', 'Nombre', 'Presentación', 'Grupo', 'Pastillas', 'Nombre Comercial', 'Ultimo Costo',
                'Cantidad Pastillas', 'Categoria', 'Categoria Medicamento', 'Refrigerado?',
                'Medicamento de alto costo', 'Restringido o controlado']
COLS_CONSUMO = ['PERIODO', 'CODIGO', 'CODIGO BODEGA', 'SIGLA_COMERCIAL_CLIENTE', 'CONSUMO TOTAL']
COLS_TRASLADOS = ['Codigo', 'Bodega Destino', 'Unidades']
COLS_CEDI = ['Codigo Articulo', 'Unidades', 'Bodega', 'Lote', 'Fecha Lote']
COLS_PROYECCION = ['Codigo', 'Codigo_Molecula', 'Pedir Dispensacion Total sin CEDI', 'Pedir Remisiones sin CEDI',
                   'Necesidad_Disp', 'Necesidad_Rem']
COLS_PENDIENTES = ['Cod. Artículo', 'Bodega', 'Npmbre EPS', 'Cant. Pendiente']
COLS_PUNTOS = ['Codigo Articulo', 'Unidades', 'Bodega', 'cod Bod']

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
        dias_b: int = Form(30),
        desde: str | None = Form(None),
        hasta: str | None = Form(None),
        mes_visual: bool = Form(False),):

    casillas = {'Archivo Maestro': maestro, 'Traslados en Transito': transito,
                'Valorizado CEDI con Lotes': cedi, 'Excel Proyección': proyeccion, 'Contrato FOMAG': cto_fomag}

    faltantes = [n for n, f in casillas.items() if f is None or not f.filename]

    if faltantes:
        return JSONResponse({"error": "Faltan archivos: " + ", ".join(faltantes)}, status_code=400)

    con_archivo = consumo is not None and bool(consumo.filename)
    if not con_archivo:
        if not desde or not hasta:
            return JSONResponse({"error": "Elige los meses de consumo (Desde y Hasta) o sube el Consumo Abastecimiento."},
                                status_code=400)
        minimo = 4 if mes_visual else 3   # el mes visual no entra al cálculo
        if len(consumos_bd.meses_entre(desde, hasta)) < minimo:
            return JSONResponse({"error": f"El Reparto necesita al menos {minimo} meses de consumo: revisa Desde y Hasta."},
                                status_code=400)
    try:
        r = Revision()

        # Lectura Maestro
        df_maestro = r.leer('Archivo Maestro', leer_con_encabezado, maestro.file, 'Codigo', columnas=COLS_MAESTRO)
        # Lectura Consumo: el archivo si lo subieron; si no, la base (después de revisar los demás archivos)
        df_consumo = None
        if con_archivo:
            df_consumo = r.leer('Consumo Abastecimiento', pd.read_excel, consumo.file, columnas=COLS_CONSUMO)
        #Lectura Transito
        df_transito = r.leer('Traslados en Transito', leer_con_encabezado, transito.file, 'Codigo',
                             columnas=COLS_TRASLADOS, vacio_ok=True)
        # Lectura CEDI
        df_cedi = r.leer('Valorizado CEDI con Lotes', leer_con_encabezado, cedi.file, 'Codigo Articulo',
                         columnas=COLS_CEDI)
        r.bodega_cedi('Valorizado CEDI con Lotes', df_cedi, es_cedi=True)
        # Lectura Proyeccion
        df_todo = r.leer('Excel Proyección', pd.read_excel, proyeccion.file, sheet_name='Todo REST CEDI', skiprows=1,
                         columnas=COLS_PROYECCION)
        df_param = None

        if df_todo is not None:  # la hoja Parametros solo se busca si el archivo sí es una Proyección
            proyeccion.file.seek(0)
            df_param = r.leer('Excel Proyección', pd.read_excel, proyeccion.file, sheet_name='Parametros', header=None)
        df_fomag = r.leer('Contrato FOMAG', leer_csv_pipe, cto_fomag.file, 'Código Articulo',
                          columnas=COLS_CTO_FOMAG, recortar=True)
        # Opcionales
        df_rec = df_pend = df_puntos = None
        if recibidos is not None and recibidos.filename:
            df_rec = r.leer('Traslados Recibidos', leer_con_encabezado, recibidos.file, 'Codigo',
                            columnas=COLS_TRASLADOS, vacio_ok=True)
            r.solo_recibidos('Traslados Recibidos', df_rec)

        if pendientes is not None and pendientes.filename:
            # la Dirección es texto libre: si trae un |, ahí se unen los pedazos
            df_pend = r.leer('Pendientes Dispensación', leer_csv_pipe, pendientes.file, 'Cod. Artículo',
                             col_texto='Dirección', columnas=COLS_PENDIENTES, recortar=True, vacio_ok=True)
        if valorizado_puntos is not None and valorizado_puntos.filename:
            df_puntos = r.leer('Valorizado Puntos', leer_con_encabezado, valorizado_puntos.file, 'Codigo Articulo',
                               columnas=COLS_PUNTOS)
            r.bodega_cedi('Valorizado Puntos', df_puntos, es_cedi=False)
        r.terminar()

        if df_consumo is None:   # no subieron el archivo: la base en los meses elegidos
            df_consumo, sin_datos = consumos_bd.consumo('abastecimiento', desde, hasta)
            if sin_datos:
                r.errores.append(f"Consumo Abastecimiento: la base no tiene datos de {', '.join(sin_datos)}.")
            r.terminar()

        dias_guarda = entradas.dias_guarda_desde_proyeccion(df_param)
        comerciales = medicamentos_comerciales(df_maestro)
        mol_map = entradas.molecula_por_codigo(df_todo)
        stock_cedi = entradas.stock_cedi_desde_archivo(df_cedi)
        pedidos = entradas.pedidos_canal_desde_proyeccion(df_todo)
        codigos_fomag = codigos_fomag_desde_archivo(df_fomag, df_maestro, comerciales)
        trans = entradas.transito_desde_archivo(df_transito)

        rec = entradas.transito_desde_archivo(df_rec, recibidos=True) if df_rec is not None else None
        pend = entradas.pendientes_desde_archivo(df_pend) if df_pend is not None else None
        stk = entradas.stock_puntos_desde_archivo(df_puntos) if df_puntos is not None else None

        info = entradas.info_producto_desde_maestro(df_maestro)
        unidades = entradas.obtener_unidades_redondeo(df_maestro)

        buffer = io.BytesIO()
        motor.generar_abastecimiento(df_consumo, stock_cedi, pedidos,
                                              codigos_fomag, trans, info, buffer, mol_map, df_cedi, comerciales,
                                              rec, unidades=unidades, pendientes=pend, stock_puntos=stk,
                                              dias_guarda=dias_guarda, dias_rotacion={'A': dias_a, 'M': dias_m, 'B': dias_b},
                                              mes_visual=mes_visual)
        buffer.seek(0)

    except ValueError as e:
        return JSONResponse({'error': str(e)}, status_code=400)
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