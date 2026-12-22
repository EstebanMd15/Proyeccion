# Graph Report - Motor_BI  (2026-12-21)

## Corpus Check
- 56 files · ~34,972 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 1, .css 1)

## Summary
- 621 nodes · 1407 edges · 31 communities (27 shown, 4 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 76 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0d111a5d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- abastecimiento/motor.py
- ProyeccionProcessor
- leer_csv_pipe
- Formularios Web y Dependencias
- test_indicadores.py
- indicadores/exportar.py
- Configuracion de Graphify
- calidad/rutas.py
- test_abastecimiento.py
- indicadores/motor.py
- test_abastecimiento.py
- conftest.py
- db.py
- base
- menu.py
- test_mejor_opcion.py
- test_consumos.py
- proyeccion/rutas.py
- indicadores/entradas.py
- indicadores/rutas.py
- abastecimiento_reparto
- test_validacion.py
- test_mejor_opcion.py
- analisis.py
- consumos.py
- base
- abastecimiento/rutas.py
- mejor_opcion_pagina
- test_proyeccion.py
- validacion.py

## God Nodes (most connected - your core abstractions)
1. `ProyeccionProcessor` - 43 edges
2. `leer_csv_pipe()` - 27 edges
3. `abastecimiento_reparto()` - 26 edges
4. `cargar_datos()` - 22 edges
5. `generar_abastecimiento()` - 20 edges
6. `Revision` - 19 edges
7. `subir()` - 18 edges
8. `indicadores_calcular()` - 15 edges
9. `mejor_opcion_generar()` - 13 edges
10. `oportunidades()` - 12 edges

## Surprising Connections (you probably didn't know these)
- `base()` --indirect_call--> `consumos()`  [INFERRED]
  Pruebas/test_consumos.py → Scripts/proyeccion/rutas.py
- `test_el_aviso_llega_a_la_casilla()` --indirect_call--> `leer_csv_pipe()`  [INFERRED]
  Pruebas/test_lectura.py → Scripts/comun/lectura.py
- `openpyxl 3.1.5` --conceptually_related_to--> `Proyeccion upload form`  [INFERRED]
  requerimientos.txt → templates/proyeccion.html
- `xlrd 2.0.2` --conceptually_related_to--> `Proyeccion upload form`  [INFERRED]
  requerimientos.txt → templates/proyeccion.html
- `correr_proyeccion()` --calls--> `cargar_datos()`  [EXTRACTED]
  Pruebas/conftest.py → Scripts/proyeccion/carga.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Period selector and consumo download pages** — templates_abastecimiento_consumo, templates_consumos, templates_abastecimiento_consumo_endpoint_rotacion_periodos [EXTRACTED 1.00]
- **Generated Excel files feeding the reparto form** — templates_abastecimiento_consumo_descargarconsumoabastecimiento, templates_proyeccion_submit_handler, templates_reparto_archivos_requeridos, templates_reparto_endpoint_abastecimiento_reparto [INFERRED 0.85]
- **Module navigation from home to Compras and Inventarios sections** — templates_home, templates_compras, templates_inventarios, templates_base_topbar_nav [INFERRED 0.95]

## Communities (31 total, 4 thin omitted)

### Community 0 - "abastecimiento/motor.py"
Cohesion: 0.08
Nodes (34): test_toda_la_necesidad_de_la_proyeccion_queda_en_el_archivo(), dias_guarda_desde_proyeccion(), filtrar_fomag_sin_contrato(), info_producto_desde_maestro(), lotes_repartibles_desde_archivo(), molecula_por_codigo(), obtener_unidades_redondeo(), pedidos_canal_desde_proyeccion() (+26 more)

### Community 1 - "ProyeccionProcessor"
Cohesion: 0.07
Nodes (5): main(), _valorizar_estado(), ProyeccionProcessor, cubrir(), suma_mol()

### Community 2 - "leer_csv_pipe"
Cohesion: 0.13
Nodes (15): csv_mantis(), test_archivo_sano_no_repara_nada(), test_columna_de_texto_que_no_existe(), test_cuenta_las_filas_reparadas(), test_fila_corta_queda_vacia_al_final(), test_la_columna_de_texto_conserva_el_pipe(), test_la_cuenta_sobrevive_al_recorte_de_columnas(), test_las_columnas_despues_del_texto_quedan_en_su_sitio() (+7 more)

### Community 3 - "Formularios Web y Dependencias"
Cohesion: 0.06
Nodes (43): fastapi, jinja2, openpyxl 3.1.5, pandas 3.0.3, PyMySQL, python-multipart, SQLAlchemy, streamlit 1.60.0 (+35 more)

### Community 4 - "test_indicadores.py"
Cohesion: 0.10
Nodes (14): _accion(), _calcular(), _fila(), _proyeccion_excel(), test_accion_sugerida(), test_calcular_muestra_el_resumen_y_descarga(), test_demandada_sin_proyeccion(), test_mes_sin_cerrar_da_error() (+6 more)

### Community 5 - "indicadores/exportar.py"
Cohesion: 0.12
Nodes (19): limpiar_df(), _celda(), exportar(), hoja_detalle(), hoja_moleculas(), hoja_oportunidades(), hoja_resumen(), hoja_top() (+11 more)

### Community 6 - "Configuracion de Graphify"
Cohesion: 0.31
Nodes (3): graphify skill (.claude/skills/graphify/SKILL.md), /graphify trigger, graphify-out knowledge graph

### Community 7 - "calidad/rutas.py"
Cohesion: 0.10
Nodes (24): armar_equipos(), armar_lectura(), contar(), estado_equipos(), estado_general(), evaluar(), jornada_actual(), _o_na() (+16 more)

### Community 8 - "test_abastecimiento.py"
Cohesion: 0.15
Nodes (11): calcular_mejor_opcion(), candidatos(), _cod(), _empates(), exportar(), _fila(), generar_mejor_opcion(), lp_desde_archivo() (+3 more)

### Community 10 - "indicadores/motor.py"
Cohesion: 0.16
Nodes (9): test_nivel_en_el_limite(), acciones(), evaluar(), indicadores(), nivel(), por_molecula(), por_tecnologia(), _razon() (+1 more)

### Community 11 - "test_abastecimiento.py"
Cohesion: 0.19
Nodes (9): _bodegas(), test_global_tiene_todas_las_bodegas_de_config(), test_no_hay_cantidades_negativas(), test_pesos_suman_100(), test_repartido_igual_en_todas_las_hojas(), test_sin_contrato_fomag_da_error(), test_sugerido_es_solo_sugerido_mas_solo_pendiente(), test_total_control_es_la_suma_de_las_bodegas() (+1 more)

### Community 12 - "conftest.py"
Cohesion: 0.16
Nodes (7): abastecimiento(), correr_abastecimiento(), correr_mejor_opcion(), hojas_del_excel(), mc(), mejor_opcion(), proyeccion()

### Community 13 - "db.py"
Cohesion: 0.39
Nodes (7): consultar_abastecimiento(), consultar_dispensacion(), consultar_real_dispensacion(), consultar_real_distribucion(), consultar_remisiones(), get_engine(), periodos_cargados()

### Community 14 - "base"
Cohesion: 0.20
Nodes (4): base(), libro(), pantalla(), resultado()

### Community 15 - "menu.py"
Cohesion: 0.60
Nodes (3): compras_pagina(), home(), inventarios_pagina()

### Community 16 - "test_mejor_opcion.py"
Cohesion: 0.17
Nodes (9): contrato(), maestro(), leer_con_encabezado(), codigos_fomag_desde_archivo(), _cum_y_expediente(), medicamentos_comerciales(), mejor_opcion_generar(), cargar_datos() (+1 more)

### Community 17 - "test_consumos.py"
Cohesion: 0.24
Nodes (9): _abrir(), _faltan(), subir(), test_carga_igual_con_la_tabla_de_la_base_que_con_el_archivo(), test_pantalla_avisa_los_meses_que_no_estan_en_la_base(), test_pantalla_sin_meses_ni_archivos_da_error(), test_reparto_avisa_los_meses_que_no_estan_en_la_base(), test_reparto_pide_al_menos_3_meses() (+1 more)

### Community 18 - "proyeccion/rutas.py"
Cohesion: 0.22
Nodes (10): consumos(), _consumos(), dashboard(), descargar(), generar(), proyeccion(), rotacion_dispensacion(), rotacion_periodos() (+2 more)

### Community 19 - "indicadores/entradas.py"
Cohesion: 0.17
Nodes (9): test_proyeccion_deja_la_molecula_como_texto(), test_proyeccion_trae_las_columnas_del_indicador(), test_real_consulta_los_periodos_del_mes(), test_real_excluye_lo_que_no_cuenta(), _codigo(), _excluidas(), leer_proyeccion(), _por_codigo() (+1 more)

### Community 20 - "indicadores/rutas.py"
Cohesion: 0.15
Nodes (12): test_mes_evaluado_es_el_mes_anterior(), test_pagina_trae_el_mes_anterior(), mes_evaluado(), _contexto(), _fila(), indicadores_pagina(), indicadores_resultado(), _mes() (+4 more)

### Community 21 - "abastecimiento_reparto"
Cohesion: 0.17
Nodes (4): test_el_aviso_llega_a_la_casilla(), abastecimiento_reparto(), Revision, indicadores_calcular()

### Community 22 - "test_validacion.py"
Cohesion: 0.15
Nodes (8): _problemas(), _problemas_pantalla(), _rotar(), test_pantalla_todas_las_casillas_avisan(), test_proyeccion_todas_las_casillas_avisan(), test_proyeccion_valorizados_cambiados(), test_reparto_transito_en_recibidos(), test_reparto_valorizados_cambiados()

### Community 23 - "test_mejor_opcion.py"
Cohesion: 0.14
Nodes (8): comparar_con_foto(), test_igual_a_la_foto(), _codigos_opciones(), test_fomag_solo_con_codigos_del_contrato(), test_igual_a_la_foto(), test_necesidad_es_neps_mas_fomag(), test_no_ofrece_descontinuados_ni_invima_excluido(), test_sin_contrato_fomag_da_error()

### Community 24 - "analisis.py"
Cohesion: 0.14
Nodes (10): test_oportunidades(), test_oportunidades_sin_documentos_aa(), test_top_corta_en_n(), test_top_por_canal_y_direccion(), _cuantos(), oportunidades(), _parte(), _pct() (+2 more)

### Community 25 - "consumos.py"
Cohesion: 0.17
Nodes (8): test_avisa_los_meses_sin_datos(), test_consulta_mes_por_mes(), test_desde_despues_de_hasta_da_error(), test_solo_se_guardan_los_meses_de_hace_2_meses_o_mas(), consumo(), _mes(), meses_entre(), se_guarda()

### Community 27 - "abastecimiento/rutas.py"
Cohesion: 0.24
Nodes (6): abastecimiento_consumo(), abastecimiento_pagina(), reparto_pagina(), respuesta_excel(), respuesta_excel_df(), indicadores_descargar()

### Community 29 - "test_proyeccion.py"
Cohesion: 0.21
Nodes (8): correr_proyeccion(), hojas_proyeccion(), test_consumo_3_meses_cuadra_con_la_fuente(), test_homologado_igual_a_cubierto_por_molecula(), test_igual_a_la_foto(), test_no_presta_mas_de_su_sobrante(), test_sin_contrato_fomag_da_error(), test_total_es_dispensacion_mas_remisiones()

## Ambiguous Edges - Review These
- `resultado.html` → `GET /dashboard/{id}`  [AMBIGUOUS]
  templates/proyeccion.html · relation: references

## Knowledge Gaps
- **10 isolated node(s):** `pandas 3.0.3`, `streamlit 1.60.0`, `GET /abastecimiento/consumo`, `seccion template variable`, `GET /rotacion/{tipo}` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 190 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **4 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProyeccionProcessor` connect `ProyeccionProcessor` to `abastecimiento/motor.py`, `indicadores/exportar.py`, `test_abastecimiento.py`, `conftest.py`, `proyeccion/rutas.py`, `test_proyeccion.py`?**
  _High betweenness centrality (0.122) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `ProyeccionProcessor` (e.g. with `rotacion_por_punto()` and `calcular_mejor_opcion()`) actually correct?**
  _`ProyeccionProcessor` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `pandas 3.0.3`, `streamlit 1.60.0`, `GET /abastecimiento/consumo` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `abastecimiento/motor.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07740112994350283 - nodes in this community are weakly interconnected._
- **Why does `leer_csv_pipe()` connect `leer_csv_pipe` to `abastecimiento/motor.py`, `test_mejor_opcion.py`, `abastecimiento_reparto`, `test_mejor_opcion.py`, `abastecimiento/rutas.py`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `leer_csv_pipe()` (e.g. with `test_el_aviso_llega_a_la_casilla()` and `abastecimiento_reparto()`) actually correct?**
  _`leer_csv_pipe()` has 4 INFERRED edges - model-reasoned connections that need verification._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `resultado.html` and `GET /dashboard/{id}`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._