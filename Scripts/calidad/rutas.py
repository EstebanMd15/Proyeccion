from datetime import datetime, date
from Scripts.calidad import sheets
from Scripts.calidad import config
import gspread
import pandas as pd
from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from Scripts.comun.plantillas import templates
from Scripts.calidad.motor import validar, armar_lectura, resumen_dia, contar, para_formulario, armar_equipos

router = APIRouter(prefix="/calidad")

def _pagina_registro(request, error=None, ok=None):
    return templates.TemplateResponse(request, "calidad_registro.html", {
        "seccion": "calidad",
        "zonas": config.CALIDAD_ZONAS,
        "bodegas": config.CALIDAD_BODEGAS,
        "error": error,
        "ok": ok,
        "zonas_frio": config.CALIDAD_ZONAS_FRIO,
        "rangos": config.CALIDAD_RANGOS,
    })

@router.get("/registro")
def registro_pagina(request: Request, ok: str | None = None):
    return _pagina_registro(request, ok=ok)

@router.post("/registro")
def registro_guardar(request: Request,
                     codigo_bodega:str = Form(...),
                     zona:str = Form(...),
                     temp_nevera: float | None = Form(None),
                     temp_ambiente: float | None = Form(None),
                     humedad: float | None = Form(None),
                     responsable_toma: str = Form(...),
                     responsable_verifica: str = Form(""),
                     verificacion:str = Form(""),
                     observaciones:str = Form("")):
    ahora = datetime.now()
    error = validar(codigo_bodega,zona,temp_nevera,temp_ambiente, humedad, ahora)
    if error:
        return _pagina_registro(request, error=error)

    lectura = armar_lectura({
        "codigo_bodega": codigo_bodega,
        "zona": zona,
        "temp_nevera": temp_nevera,
        "temp_ambiente": temp_ambiente,
        "humedad": humedad,
        "responsable_toma": responsable_toma,
        "responsable_verifica": responsable_verifica,
        "verificacion": verificacion,
        "observaciones": observaciones,
    }, ahora)
    try:
        sheets.agregar_lectura(lectura)
    except gspread.exceptions.APIError:
        return _pagina_registro(request, error="No se pudo guardar en Google Sheets, Intente de nuevo.")
    return RedirectResponse(f"/calidad/registro?ok={lectura['ID']}", status_code=303)

@router.get("/dashboard")
def dashboard(request: Request, fecha: date | None = None):
    fecha = fecha or date.today()
    error = None
    try:
        df = sheets.leer_lecturas()
    except gspread.exceptions.APIError:
        df = pd.DataFrame(columns=sheets._get_encabezados())
        df['Fecha'] = pd.to_datetime(df['Fecha'], format="%d/%m/%Y")
        error = "No se pudo leer Google Sheets, Intente de nuevo."
    dia = df[df["Fecha"].dt.date == fecha]
    try:
        df_eq = sheets.leer_equipos()
        equipos = {f["PUNTO DE SERVICIO"]: f for f in df_eq.to_dict("records")}
    except gspread.exceptions.APIError:
        equipos = None
        error = error or "No se pudo leer los equipos en Google Sheets."
    filas = resumen_dia(dia, equipos, fecha)
    alertas = dia[dia["Estado"] != "CONFORME"]

    return templates.TemplateResponse(request, "calidad_dashboard.html", {
        "seccion": "calidad",
        "fecha": fecha,
        "jornadas": list(config.CALIDAD_JORNADAS),
        "filas": filas,
        "conteo": contar(filas),
        "alertas": alertas.to_dict("records"),
        "error": error,
    })

@router.get("/equipos")
def equipos_pagina(request: Request, codigo: str | None = None, ok: str | None = None):
    valores, registrado, error = {}, False, None
    if codigo in config.CALIDAD_BODEGAS:
        try:
            df = sheets.leer_equipos()
            del_punto = df[df["PUNTO DE SERVICIO"] == config.CALIDAD_BODEGAS[codigo]]
            if not del_punto.empty:
                fila = del_punto.iloc[0].to_dict()
                valores = para_formulario(fila)
                registrado = str(fila.get("REGISTRADO")).upper() == "TRUE"
        except gspread.exceptions.APIError:
            error = "No se pudo leer Google Sheets, Intente de nuevo."
    return templates.TemplateResponse(request, "calidad_equipos.html", {
        "seccion": "calidad",
        "bodegas": config.CALIDAD_BODEGAS,
        "codigo": codigo,
        "valores": valores,
        "registrado": registrado,
        "max_termometros": config.CALIDAD_MAX_TERMOMETROS,
        "max_termohigros": config.CALIDAD_MAX_TERMOHIGROMETROS,
        "ok": ok,
        "error": error,
    })

@router.post("/equipos")
async def equipos_guardar(request: Request):
    form = await request.form()
    codigo = form.get("codigo_bodega", "")
    if codigo not in config.CALIDAD_BODEGAS:
        return RedirectResponse("/calidad/equipos", status_code=303)
    try:
        sheets.guardar_equipos(armar_equipos(codigo, form))
    except gspread.exceptions.APIError:
        return RedirectResponse(f"/calidad/equipos?codigo={codigo}&ok=error", status_code=303)
    return RedirectResponse(f"/calidad/equipos?codigo={codigo}&ok=1", status_code=303)
