import uuid
from datetime import timedelta
import pandas as pd
from Scripts.calidad import config

def evaluar(valor, rango):
    if valor is None:
        return "N/A"
    if valor < rango['min'] or valor > rango['max']:
        return "CRITICO"
    if valor <= rango['alerta_min'] or valor >= rango['alerta_max']:
        return "PREVENTIVO"
    return "CONFORME"

def estado_general(estados):
    if "CRITICO" in estados:
        return "CRITICO"
    if "PREVENTIVO" in estados:
        return "PREVENTIVO"
    return "CONFORME"

def jornada_actual(ahora):
    hora = ahora.time()
    for nombre, (inicio, fin) in config.CALIDAD_JORNADAS.items():
        if inicio <= hora <= fin:
            return nombre
    return None

def _o_na(valor):
    return "N/A" if valor is None else valor

def armar_lectura(datos, ahora):
    rangos = config.CALIDAD_RANGOS
    es_frio = datos["zona"] in config.CALIDAD_ZONAS_FRIO

    # 1) Evaluar cada medida según el tipo de zona
    if es_frio:
        cumple_nevera = evaluar(datos["temp_nevera"], rangos["nevera"])
        cumple_ambiente = "N/A"
        cumple_humedad = "N/A"
    else:
        cumple_nevera = "N/A"
        cumple_ambiente = evaluar(datos["temp_ambiente"], rangos["ambiente"])
        cumple_humedad = evaluar(datos["humedad"], rangos["humedad"])

    # 2) Estado general con los tres resultados
    estado = estado_general([cumple_nevera, cumple_ambiente, cumple_humedad])

    # 3) Diccionario con los nombres EXACTOS de los encabezados de BD_LECTURAS
    return {
        "ID": uuid.uuid4().hex[:8].upper(),
        "Código de Bodega": datos["codigo_bodega"],
        "Punto de Dispensación": config.CALIDAD_BODEGAS.get(datos["codigo_bodega"], ""),
        "Jornada": jornada_actual(ahora) or "Fuera de Horario",
        "Fecha": ahora.strftime("%Y-%m-%d"),
        "Hora": ahora.strftime("%H:%M"),
        "Zona": datos["zona"],
        "Municipio": "",
        "Responsable (Toma)": datos["responsable_toma"],
        "Responsable (Verifica)": datos["responsable_verifica"],
        "Temp. Nevera (°C)": _o_na(datos["temp_nevera"]) if es_frio else "N/A",
        "Temp. Ambiente (°C)": "N/A" if es_frio else _o_na(datos["temp_ambiente"]),
        "Humedad (%)": "N/A" if es_frio else _o_na(datos["humedad"]),
        "Cumple Nevera": cumple_nevera,
        "Cumple Ambiente": cumple_ambiente,
        "Cumple Humedad": cumple_humedad,
        "Estado": estado,
        "Verificación": datos["verificacion"],
        "Observaciones / Acciones correctivas": datos["observaciones"] or "N/A",
    }

def validar(codigo_bodega, zona, temp_nevera, temp_ambiente, humedad, ahora):
    if codigo_bodega not in config.CALIDAD_BODEGAS:
        return "El código de bodega no existe"
    if zona not in config.CALIDAD_ZONAS:
        return "Zona no válida"
    if zona in config.CALIDAD_ZONAS_FRIO:
        if temp_nevera is None:
            return "Para nevera / cuarto frío debe ingresar la temperatura."
    else:
        if temp_ambiente is None or humedad is None:
            return "Debe ingresar la temperatura ambiente y la humedad."
    if config.CALIDAD_VALIDAR_HORARIO and jornada_actual(ahora) is None:
        return "Fuera del horario de registro (9:00-10:00 y 15:00-16:00)."
    return None

def resumen_dia(dia, equipos, hoy):
    filas = []
    for codigo, nombre in config.CALIDAD_BODEGAS.items():
        del_punto = dia[dia["Código de Bodega"] == codigo]
        fila = {"codigo": codigo, "punto": nombre}
        if equipos is None:
            fila["Equipos"] = "SIN DATOS"
        else:
            fila["Equipos"] = estado_equipos(equipos.get(fila["punto"]), hoy)
        for jornada in config.CALIDAD_JORNADAS:
            estados = del_punto.loc[del_punto["Jornada"] == jornada, "Estado"].tolist()
            fila[jornada] = estado_general(estados) if estados else "PENDIENTE"
        filas.append(fila)
    return filas

def contar(filas):
    conteo = {}
    for jornada in config.CALIDAD_JORNADAS:
        estados = [f[jornada] for f in filas]
        conteo[jornada] = {e: estados.count(e) for e in ("CONFORME", "PREVENTIVO", "CRITICO", "PENDIENTE")}
    return conteo

def armar_equipos(codigo, form):
    """Form: datos del formularios. los campos se llaman ifual que los encabezados de la fila 2"""
    equipos = {"PUNTO DE SERVICIO": config.CALIDAD_BODEGAS[codigo]}
    registrado = False
    for tipo, cantidad in (("TERMOMETRO", config.CALIDAD_MAX_TERMOMETROS),
                           ("TERMOHIGRO", config.CALIDAD_MAX_TERMOHIGROMETROS)):
        for i in range(1, cantidad + 1):
            serie = form.get(f"{tipo}_SERIE_{i}", "").strip()
            calib = form.get(f"{tipo}_CALIB_{i}", "").strip()
            equipos[f"{tipo}_SERIE_{i}"] = serie or "N/R"
            equipos[f"{tipo}_CALIB_{i}"] = calib or "N/R"
            if serie:
                registrado = True
    equipos["REGISTRADO"] = "TRUE" if registrado else "FALSE"
    return equipos

def para_formulario(fila):
    """Convierte una fila del sheet en valores para los <input>: 'N/A' = '' y fecha d/m/yyyy = yyyy/mm/dd."""
    valores = {}
    for clave, valor in fila.items():
        valor = str(valor)
        if valor == "N/R":
            valor = ""
        elif "_CALIB_" in clave and valor:
            fecha = pd.to_datetime(valor, format="%d/%m/%Y", errors="coerce")
            valor = "" if pd.isna(fecha) else fecha.strftime("%Y-%m-%d")
        valores[clave] = valor
    return valores

def estado_equipos(fila, hoy):
    if not fila or str(fila.get("REGISTRADO")).upper() != "TRUE":
        return "SIN REGISTRO"
    estados = []
    for clave, serie in fila.items():
        if "_SERIE_" not in clave or str(serie) in ("", "N/R"):   # No es una serie o el equipo no existe
            continue
        calib = str(fila.get(clave.replace("_SERIE_", "_CALIB_"), ""))
        fecha = pd.to_datetime(calib, format="%d/%m/%Y", errors="coerce")
        if pd.isna(fecha):
            estados.append("VENCIDO")
            continue
        vence = fecha.date() + timedelta(days=config.CALIDAD_VIGENCIA_CALIBRACION_DIAS)
        if vence < hoy:
            estados.append("VENCIDO")
        elif (vence - hoy).days <= config.CALIDAD_AVISO_CALIBRACION_DIAS:
            estados.append("POR VENCER")
        else:
            estados.append("AL DIA")
    for e in ("VENCIDO", "POR VENCER"):
        if e in estados:
            return e
    return "AL DIA"