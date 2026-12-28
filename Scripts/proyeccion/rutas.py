import io
import uuid

from fastapi import APIRouter, Request, File, UploadFile, Form
from datetime import date

from fastapi.responses import JSONResponse
from Scripts.proyeccion.carga import cargar_datos
from Scripts.proyeccion.exportar import exportar_excel
from Scripts.proyeccion.motor import ProyeccionProcessor
from Scripts.comun.plantillas import templates
from Scripts.comun.respuestas import respuesta_excel, respuesta_excel_df
from Scripts.comun import db
from Scripts.comun import consumos as consumos_bd   # 'consumos' ya es la página /consumos
from Scripts.comun.validacion import Revision

router = APIRouter()

resultados = {}
MAX_RESULTADOS = 20   # dashboards guardados en memoria; al pasarse se descartan los mas viejos

def _subido(archivo):
    return archivo is not None and bool(archivo.filename)


def _consumos(dispensacion, remisiones, desde, hasta):
    """Consumo de Dispensacion y Remisiones: el archivo si lo subieron; si no, la base en los meses elegidos."""
    disp = dispensacion.file if _subido(dispensacion) else None
    rem = remisiones.file if _subido(remisiones) else None
    if disp is not None and rem is not None:
        return disp, rem
    if not desde or not hasta:
        raise ValueError('Elige los meses de consumo (Desde y Hasta) o sube los archivos de consumo.')
    r = Revision()
    for nombre, fuente, casilla in (('dispensacion', disp, 'Consumo Dispensación'),
                                    ('remisiones', rem, 'Consumo Remisiones')):
        if fuente is None:
            tabla, sin_datos = consumos_bd.consumo(nombre, desde, hasta)
            if sin_datos:
                r.errores.append(f"{casilla}: la base no tiene datos de {', '.join(sin_datos)}.")
            if nombre == 'dispensacion':
                disp = tabla
            else:
                rem = tabla
    r.terminar()
    return disp, rem


@router.post("/generar")
def generar(request: Request,
        maestro: UploadFile | None = File(None),
        dispensacion: UploadFile | None = File(None),
        remisiones: UploadFile | None = File(None),
        stock_bodega: UploadFile | None = File(None),
        stock_puntos: UploadFile | None= File(None),
        moleculas: UploadFile | None = File(None),
        pend_disp: UploadFile | None = File(None),
        pend_com: UploadFile | None = File(None),
        cto_fomag: UploadFile | None = File(None),
        cob_disp_a: int = Form(...),
        cob_disp_m: int = Form(...),
        cob_disp_b: int = Form(...),
        lead_disp: int = Form(...),
        seg_disp: int = Form(...),
        cob_rem_a: int = Form(...),
        cob_rem_m: int = Form(...),
        cob_rem_b: int = Form(...),
        lead_rem: int = Form(...),
        seg_rem: int = Form(...),
        umbral_a: int = Form(...),
        umbral_m: int = Form(...),
        accion: str = Form(...),
        desde: str | None = Form(None),
        hasta: str | None = Form(None),
        mes_visual: bool = Form(False),

):
    archivos = {
        "Maestro": maestro,
        "Bodega (CEDI)": stock_bodega,
        "Puntos": stock_puntos,
        "Moléculas": moleculas,
        "Contrato FOMAG": cto_fomag,
    }
    faltantes = [nombre for nombre, f in archivos.items() if f is None or not f.filename]
    if faltantes:
        return templates.TemplateResponse(request, "proyeccion.html", {
            "error": "Faltan estos archivos: " + ", ".join(faltantes),
        })
    cobertura_dias_DISP = {"A": cob_disp_a, "M": cob_disp_m, "B": cob_disp_b}
    cobertura_dias_REM = {"A": cob_rem_a, "M": cob_rem_m, "B": cob_rem_b}
    try:
        disp, rem = _consumos(dispensacion, remisiones, desde, hasta)
        datos, codigos_fomag = cargar_datos(
            maestro.file, disp, rem, stock_bodega.file,
            stock_puntos.file, moleculas.file,
            pend_disp.file if pend_disp and pend_disp.filename else None,
            pend_com.file if pend_com and pend_com.filename else None,
            cto_fomag.file
        )
        proc = ProyeccionProcessor(
            *datos,
            cobertura_dias_DISP=cobertura_dias_DISP,
            lead_time_dias_DISP=lead_disp,
            dias_seguridad_DISP=seg_disp,
            cobertura_dias_REMI=cobertura_dias_REM,
            lead_time_dias_REMI=lead_rem,
            dias_seguridad_REMI=seg_rem,
            umbral_A=umbral_a,
            umbral_M=umbral_m,
            codigos_fomag=codigos_fomag,
            mes_visual=mes_visual,
        )
        proc.procesar()
        buffer = io.BytesIO()
        exportar_excel(proc, buffer=buffer)
    except ValueError as e:
        return JSONResponse({"error": str(e)}, status_code=400)
    except Exception as e:
        return JSONResponse({"error": "No se pudo generar la proyeccion. Revisa que los archivos sean "
                                      "correctos y con el mismo rango de meses. (" + str(e) + ")"},
                            status_code=400)

    if accion == "descargar":
        return respuesta_excel(
            buffer,
    f"Proyeccion-{date.today():%Y-%m-%d}.xlsx",
        )


    df = proc.maestro_consumo

    # Cada tarjeta es un modelo distinto con SUS columnas (valorizado y unidades).
    # Se calcula tanto el resumen (tarjeta) como la tabla de proveedores de cada uno,
    # para que al hacer clic en una tarjeta la tabla muestre ese modelo.
    modelos = [
        ("Restando CEDI y PUNTOS", "Valorizado Ult Costo",           "Valorizado Promedio",           "Cantidad a Pedir"),
        ("Solo restando CEDI",     "Valorizado Ult Costo sin CEDI",  "Valorizado Promedio sin CEDI",  "Cantidad a Pedir sin CEDI"),
        ("Solo restando PUNTOS",   "Valorizado Ult Costo sin PUNTOS","Valorizado Promedio sin PUNTOS","Cantidad a Pedir sin PUNTOS"),
    ]

    tarjetas = []
    val_pend_total = df['Valorizado Pendientes Total'].sum()
    pendientes = {
        "pend_com": f"{int(df['Pendientes_Comercial'].sum()):,}",
        "val_pend_com": f"{df['Valorizado Pendientes Com'].sum():,.0f}",
        "pend_disp": f"{int(df['Pendientes_Dispensacion'].sum()):,}",
        "val_pend_disp": f"{df['Valorizado Pendientes Disp'].sum():,.0f}",
        "pend_total": f"{int(df['Pendientes Total'].sum()):,}",
        "val_pend_total": f"{val_pend_total:,.0f}",

    }
    for titulo, col_ult, col_prom, col_und in modelos:
        ult = df[col_ult].sum()
        prom = df[col_prom].sum()
        tarjetas.append({
            "titulo": titulo,
            "ult": f"{df[col_ult].sum():,.0f}",
            "prom": f"{df[col_prom].sum():,.0f}",
            "und": f"{int(df[col_und].sum()):,}",
            "tot_ult": f"{ult + val_pend_total:,.0f}",
            "tot_prom": f"{prom + val_pend_total:,.0f}",
            **pendientes,
        })

    download_id = uuid.uuid4().hex
    resultados[download_id] = {
        "excel": buffer.getvalue(),
        "tarjetas": tarjetas,
    }
    # No dejar crecer la memoria sin limite: descartar los dashboards mas viejos.
    while len(resultados) > MAX_RESULTADOS:
        resultados.pop(next(iter(resultados)))
    return JSONResponse({"id": download_id})

@router.get("/dashboard/{download_id}")
def dashboard(request: Request, download_id: str):
    data = resultados.get(download_id)
    if data is None:
        return templates.TemplateResponse(request, "proyeccion.html", {
            "error": "Ese dashboard ya no está disponible (se reinició el servidor). Genera la proyección de nuevo."
        })
    return templates.TemplateResponse(request, "resultado.html", {
        "tarjetas": data["tarjetas"],
        "download_id": download_id,
    })
@router.get("/descargar/{download_id}")
def descargar(download_id: str):
    data = resultados.get(download_id)
    if data is None:
        return JSONResponse({"error": "Archivo no disponible. Genera la proyección de nuevo."}, status_code=404)
    return respuesta_excel(
        io.BytesIO(data['excel']),
        f"Proyeccion-{date.today():%Y-%m-%d}.xlsx",

    )



@router.get("/rotacion/dispensacion")
def rotacion_dispensacion(desde: str, hasta: str):
    df = db.consultar_dispensacion(desde, hasta)
    return respuesta_excel_df(df, "Rotacion_Dispensacion.xlsx")
@router.get("/rotacion/remisiones")
def rotacion_remisiones(desde: str, hasta: str):
    df = db.consultar_remisiones(desde, hasta)
    return respuesta_excel_df(df, "Rotacion_remisiones.xlsx")

@router.get("/proyeccion")
def proyeccion(request: Request):
    return templates.TemplateResponse(request, "proyeccion.html", {"seccion": "compras"})

@router.get("/consumos")
def consumos(request: Request):
    return templates.TemplateResponse(request, "consumos.html", {"seccion": "compras"})

@router.get("/rotacion/periodos")
def rotacion_periodos():
    return JSONResponse(db.periodos_cargados())