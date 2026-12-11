#Interruptor de redondeo de blister para aplicarlo o no al abastecimiento
REDONDEO_BLISTER_ABASTECIMIENTO = False
#Cantidades mayores a este umbral se redondean por blister, menor a caja o presentación
UMBRAL_BLISTER = 112
#Nombre columna
COLUMNA_BLISTER = "Cant. Blister"
#Porcentaje de abastecimiento propio
PORCENTAJE_ABASTECIMIENTO = 0.75
# Rotacion A/M/B de cada código dentro de su punto (Pareto sobre el consumo ponderado del punto)
UMBRAL_A_ABASTECIMIENTO = 80
UMBRAL_M_ABASTECIMIENTO = 95

BODEGAS_ABASTECIMIENTO = {
    '280': 'DISP. MENNAR 1',
    '284': 'DISP. MENNAR SANTANDER 1',
    '288': 'DISP. MENNAR PUERTO TEJADA 1',
    '292': 'DISP. MENNAR BOLIVAR 1',
    '296': 'DISP. MENNAR GUAPI 1',
    '300': 'DISP. MENNAR TIMBIQUI 1',
    '304': 'DISP. MENNAR MIRANDA 1',
    '308': 'DISP. MENNAR EL TAMBO 1',
    '312': 'DISP. MENNAR TIMBIO 1',
    '316': 'DISP. MENNAR PIENDAMO 1',
    '320': 'DISP. MENNAR ARGELIA 1',
    '324': 'DISP. MENNAR MORALES 1',
    '328': 'DISP. MENNAR PATIA 1',
    '332': 'DISP. MENNAR CALOTO 1',
    '336': 'DISP. MENNAR VILLA RICA 1',
    '340': 'DISP. MENNAR CORINTO 1',
    '344': 'DISP. MENNAR ROSAS 1',
    '348': 'DISP. MENNAR LA VEGA 1',
    '352': 'DISP. MENNAR SOTARA 1',
    '357': 'DISP. MENNAR LA SIERRA 1',
    '365': 'DISP. MENNAR GUACHENE 1',
    '369': 'DISP. MENNAR SILVIA 1',
    '373': 'DISP. MENNAR SUAREZ 1',
    '377': 'DISP. MENNAR PADILLA 1',
    '381': 'DISP. MENNAR CAJIBIO 1',
    '385': 'DISP. MENNAR MERCADERES 1',
    '389': 'DISP. MENNAR TOTORO 1',
    '395': 'DISP. MENNAR ALMAGUER 1',
    '404': 'DISP. MENNAR BALBOA 1',
    '409': 'DISP. MENNAR BUENOS AIRES 1',
    '413': 'DISP. MENNAR FLORENCIA 1',
    '417': 'DISP. MENNAR INZA 1',
    '421': 'DISP. MENNAR JAMBALO 1',
    '429': 'DISP. MENNAR PAEZ 1',
    '437': 'DISP. MENNAR SAN SEBASTIAN 1',
    '441': 'DISP. MENNAR SUCRE 1',
    '445': 'DISP. MENNAR SANTA ROSA 1',
    '465': 'DISP. MENNAR TORIBIO 1',
    '469': 'DISP. MENNAR CALDONO 2',
    '475': 'DISP. MENNAR 4',
    '486': 'DISP. MENNAR PIAMONTE 1',
    '509': 'DISP. MENNAR 5',
    '524': 'DISP. MENNAR 2',
    '433': 'DISP. MENNAR PURACE 1',
}

ZONAS_ABASTECIMIENTO = {
    'ZONA 1': [
        '524', '475', '308', '413', '365',
        '357', '385', '316', '437', '445',
        '284', '352', '389', '336',
    ],
    'ZONA 2': [
        '509', '395', '320', '292', '409',
        '469', '332', '340', '421', '304',
        '324', '369', '373', '300', '433',
    ],
    'ZONA 3': [
        '280', '404', '381', '296', '417',
        '348', '377', '429', '328', '486',
        '288', '344', '441', '312', '465',
    ]

}

GRUPOS_DISTANCIA_ABASTECIMIENTO = {
    # 1 - Popayan
    '280': 1, '524': 1, '475': 1, '509': 1,
    # 2 - Cerca
    '381': 2, '312': 2, '316': 2, '389': 2, '352': 2, '344': 2, '357': 2, '433': 2, '308': 2, '324': 2,
    # 3 - Media
    '369': 3, '469': 3, '421': 3, '465': 3, '332': 3, '284': 3, '336': 3, '377': 3, '365': 3, '288': 3,
    '304': 3, '340': 3, '373': 3, '409': 3, '348': 3, '441': 3, '445': 3, '328': 3, '385': 3, '292': 3, '404': 3,
    # 4 - Lejos
    '320': 4, '486': 4, '437': 4, '395': 4, '413': 4, '429': 4, '417': 4, '296': 4, '300': 4,
}