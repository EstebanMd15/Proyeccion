from fastapi import FastAPI

from Scripts import menu
from Scripts.mejor_opcion import rutas as rutas_mejor_opcion
from Scripts.abastecimiento import rutas as rutas_abastecimiento
from Scripts.calidad import rutas as rutas_calidad
from Scripts.proyeccion import rutas as rutas_proyeccion
from Scripts.indicadores import rutas as rutas_indicadores

from fastapi.staticfiles import StaticFiles


app = FastAPI()
app.include_router(rutas_calidad.router)
app.include_router(rutas_mejor_opcion.router)
app.include_router(menu.router)
app.include_router(rutas_abastecimiento.router)
app.include_router(rutas_proyeccion.router)
app.include_router(rutas_indicadores.router)

app.mount("/static", StaticFiles(directory="static"), name="static")
