"""Guarda la foto e las hojas de la proyeccion con los archivos de Datos/PRUEBAS.
Correr SOLO cuando el resultado actual es el correcto: python -m Pruebas.tomar_foto"""
import pandas as pd

from Pruebas.conftest import FOTO, correr_proyeccion
from Scripts.proyeccion.exportar import construir_hojas

if __name__ == '__main__':
    hojas =construir_hojas(correr_proyeccion())
    hojas.pop('Parametros', None) #Trae la fecha de generación: cambia en cada corrida
    pd.to_pickle(hojas, FOTO)
    for nombre, df in hojas.items():
        print(f"{nombre}: {len(df)} filas, {len(df.columns)} columnas")
    print(f"Foto guardada en {FOTO}")