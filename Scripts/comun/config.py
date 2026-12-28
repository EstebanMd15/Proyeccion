import os

DB_URL = os.environ.get("PROYECCION_DB_URL")

APARTAR_ULTIMO_MES_VISUAL = False   # solo para la consola; en la web lo decide la casilla de la pantalla
SUFIJO_EXCLUIDO = 'AA'   # documentos que terminan en AA: dispensacion doble, no son consumo
CONTRATO_FOMAG_VIGENTE = 'PROV_FOMAG_2026'
TEXTO_MATRIZ = ('CODIGO MATRIZ DE RIESGO')
CODIGOS_MATRIZ_RIESGO = ('M01856', 'M00658', 'M00743', 'M00555', 'M02769', 'M02872', 'M00358', 'M01880', 'M00955',
                         'M01979', 'M01023', 'M02431', 'N00081', 'M00439', 'M03133', 'M02712', 'M00730', 'M00731',
                         'N00002', 'M01070', 'M04052', 'M00149', 'M02418', 'DM00208', 'M01606', 'M00826', 'M03715',
                         'M01245', 'M00147', 'M01434', 'DM01472', 'DM00519', 'M00148', 'M03680', 'N00024','N00025')
