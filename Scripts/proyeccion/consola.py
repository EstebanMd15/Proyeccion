from Scripts.proyeccion.carga import cargar_datos, cargar_codigos_fomag
from Scripts.proyeccion.exportar import exportar_excel
from Scripts.proyeccion.motor import ProyeccionProcessor
from Scripts.proyeccion.config import RUTA_DISPENSACION, RUTA_MAESTRO, RUTA_MOLECULAS, RUTA_PENDIENTES_DISP, \
    RUTA_PENDIENTES_REM, RUTA_REMISIONES, RUTA_STOCK_BODEGA, RUTA_STOCK_PUNTOS, RUTA_CTO_FOMAG



def main():
    datos = cargar_datos(RUTA_MAESTRO, RUTA_DISPENSACION, RUTA_REMISIONES, RUTA_STOCK_BODEGA,
                         RUTA_STOCK_PUNTOS, RUTA_MOLECULAS, RUTA_PENDIENTES_DISP, RUTA_PENDIENTES_REM)

    codigos_fomag = cargar_codigos_fomag(RUTA_CTO_FOMAG, datos[0])
    processor = ProyeccionProcessor(*datos, codigos_fomag=codigos_fomag)

    processor.procesar()

    processor.auditoria_integridad()
    processor.imprimir_resumen_contratos()
    exportar_excel(processor)

    df = processor.maestro_consumo
    cantPas = df['Cantidad Pastillas']

    a_m_disp = df['Rotacion_Dispensacion'].isin(['A', 'M']) & (cantPas >= 2)
    malos_disp = df[a_m_disp & (df['Pedir_Dispensacion_Total'] % cantPas != 0)]
    print('A/M disp fuera del multiplo: ', len(malos_disp))

    a_m_rem = df['Rotacion_Remisiones'].isin(['A', 'M']) & (cantPas >= 2)
    malos_rem = df[a_m_rem & (df['Pedir_Remisiones'] % cantPas != 0)]
    print('A/M rem fuera del multiplo: ', len(malos_rem))

    for col, rot in [('Pedir_Dispensacion_Total', 'Rotacion_Dispensacion'),
                     ('Pedir_Remisiones', 'Rotacion_Remisiones')]:
        rot_B = (df[rot] == 'B') & (cantPas >= 2)

        fuera = df[rot_B & (df[col] % cantPas != 0)]
        print(f'B {col} fuera del multiplo: ', len(fuera))

if __name__ == '__main__':
    main()