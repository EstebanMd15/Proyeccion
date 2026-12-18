import io
import pandas as pd

def leer_con_encabezado(ruta, col_clave, max_filas=10, **kwargs):
    filas_encabezado = None
    preview = pd.read_excel(ruta, header=None, nrows=max_filas)
    for i in range(len(preview)):
        valores_fila = preview.iloc[i].astype(str).str.strip().values
        if col_clave in valores_fila:
            filas_encabezado = i
            break
    if filas_encabezado is None:
        raise ValueError(f"no se encontró '{col_clave}' en las primeras {max_filas} filas")
    df = pd.read_excel(ruta, skiprows=filas_encabezado, **kwargs)

    if str(df.columns[0]).startswith('Unnamed') and df.iloc[:, 0].isna().all():
        df = df.drop(columns=df.columns[0])
    return df

def leer_csv_pipe(ruta, col_clave, cols=None, max_filas=10, encoding='latin-1', col_texto=None):
    """Lee un exporte de Mantis (separado por |, primera fila banner).
    Si un texto libre trae un | adentro, la fila sale con campos de más: con col_texto se unen los pedazos
    en esa columna; sin col_texto el archivo se rechaza. df.attrs['filas_reparadas'] dice cuántas se repararon"""
    if isinstance(ruta, (str, bytes)) or hasattr(ruta, '__fspath__'):
        with open(ruta, 'rb') as fh:
            crudo = fh.read()
    else:
        crudo = ruta.read()
    texto = crudo.decode(encoding)

    # Se parte por '\n' (y se quita el '\r'), igual que read_csv, para que las filas cuadren con las de pandas
    lineas = [l.rstrip('\r') for l in texto.split('\n')]
    fila_encabezado = next((i for i, l in enumerate(lineas[:max_filas])
                            if col_clave in [c.strip() for c in l.split('|')]), None)
    if fila_encabezado is None:
        raise ValueError(f"no se encontró '{col_clave}' en las primeras {max_filas} filas")
    encabezado = [c.strip() for c in lineas[fila_encabezado].split('|')]
    n_campos = len(encabezado)

    # Las filas con campos de más se arreglan ANTES de pandas: si la primera fila de datos trae un campo
    # de más, pandas tomaría la primera columna como índice y correría todo el archivo sin avisar
    malas = 0
    for i in range(fila_encabezado + 1, len(lineas)):
        campos = lineas[i].split('|')
        if len(campos) <= n_campos:
            continue
        malas += 1
        if col_texto is None or col_texto not in encabezado:
            continue  # se rechaza abajo, después de contarlas todas
        i_texto = encabezado.index(col_texto)
        campos = _unir_en_columnas(campos, n_campos, i_texto)
        # entre comillas, para que pandas lea el texto con su | como un solo campo
        campos[i_texto] = '"' + campos[i_texto].replace('"', '""') + '"'
        lineas[i] = '|'.join(campos)
    if malas and col_texto is None:
        raise ValueError(f'{malas} filas traen campos de más (un | dentro de un texto) '
                         'y no se sabe en qué columna repararlas')
    if malas and col_texto not in encabezado:
        raise ValueError(f"{malas} filas traen campos de más y no se encontró la columna de texto "
                         f"'{col_texto}' para repararlas")

    df = pd.read_csv(io.StringIO('\n'.join(lineas[fila_encabezado:])), sep='|', dtype=str, engine='python')
    df.columns = df.columns.str.strip()
    if cols:
        df = df[cols]
    df = df.apply(lambda s: s.str.strip())
    df.attrs['filas_reparadas'] = malas  # después del apply, para que no se pierda
    return df

def _unir_en_columnas(campos, n_campos, i_texto):
    """Une en la columna del texto libre (i_texto) los pedazos que dejó el pipe de más.
    Lo de antes de esa columna queda alineado desde la izquierda; lo de después, desde la derecha"""
    extra = len(campos) - n_campos
    return campos[:i_texto] + ['|'.join(campos[i_texto:i_texto + extra + 1])] + campos[i_texto + extra + 1:]