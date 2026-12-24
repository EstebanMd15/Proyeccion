# Graph Report - Motor_BI  (2026-12-23)

## Corpus Check
- 56 files · ~35,492 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 1, .css 1)

## Summary
- 631 nodes · 1425 edges · 25 communities (22 shown, 3 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 76 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3506ad8d`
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
- db.py
- top
- base
- menu.py
- test_mejor_opcion.py
- conftest.py
- csv_mantis
- indicadores/entradas.py
- test_proyeccion.py
- _unir_en_columnas
- _calcular
- analisis.py
- proyeccion/rutas.py

## God Nodes (most connected - your core abstractions)
1. `ProyeccionProcessor` - 44 edges
2. `leer_csv_pipe()` - 27 edges
3. `abastecimiento_reparto()` - 26 edges
4. `cargar_datos()` - 22 edges
5. `generar_abastecimiento()` - 20 edges
6. `Revision` - 19 edges
7. `subir()` - 18 edges
8. `indicadores_calcular()` - 15 edges
9. `mejor_opcion_generar()` - 13 edges
10. `consumo()` - 12 edges

## Surprising Connections (you probably didn't know these)
- `base()` --indirect_call--> `consumos()`  [INFERRED]
  Pruebas/test_consumos.py → Scripts/proyeccion/rutas.py
- `openpyxl 3.1.5` --conceptually_related_to--> `Proyeccion upload form`  [INFERRED]
  requerimientos.txt → templates/proyeccion.html
- `xlrd 2.0.2` --conceptually_related_to--> `Proyeccion upload form`  [INFERRED]
  requerimientos.txt → templates/proyeccion.html
- `correr_proyeccion()` --calls--> `cargar_datos()`  [EXTRACTED]
  Pruebas/conftest.py → Scripts/proyeccion/carga.py
- `correr_proyeccion()` --calls--> `ProyeccionProcessor`  [EXTRACTED]
  Pruebas/conftest.py → Scripts/proyeccion/motor.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Period selector and consumo download pages** — templates_abastecimiento_consumo, templates_consumos, templates_abastecimiento_consumo_endpoint_rotacion_periodos [EXTRACTED 1.00]
- **Generated Excel files feeding the reparto form** — templates_abastecimiento_consumo_descargarconsumoabastecimiento, templates_proyeccion_submit_handler, templates_reparto_archivos_requeridos, templates_reparto_endpoint_abastecimiento_reparto [INFERRED 0.85]
- **Module navigation from home to Compras and Inventarios sections** — templates_home, templates_compras, templates_inventarios, templates_base_topbar_nav [INFERRED 0.95]

## Communities (25 total, 3 thin omitted)

### Community 0 - "abastecimiento/motor.py"
Cohesion: 0.06
Nodes (38): test_toda_la_necesidad_de_la_proyeccion_queda_en_el_archivo(), dias_guarda_desde_proyeccion(), filtrar_fomag_sin_contrato(), info_producto_desde_maestro(), lotes_repartibles_desde_archivo(), molecula_por_codigo(), obtener_unidades_redondeo(), pedidos_canal_desde_proyeccion() (+30 more)

### Community 1 - "ProyeccionProcessor"
Cohesion: 0.06
Nodes (5): main(), _valorizar_estado(), ProyeccionProcessor, cubrir(), suma_mol()

### Community 2 - "leer_csv_pipe"
Cohesion: 0.17
Nodes (14): test_archivo_sano_no_repara_nada(), test_columna_de_texto_que_no_existe(), test_cuenta_las_filas_reparadas(), test_el_aviso_llega_a_la_casilla(), test_fila_corta_queda_vacia_al_final(), test_la_columna_de_texto_conserva_el_pipe(), test_la_cuenta_sobrevive_al_recorte_de_columnas(), test_las_columnas_despues_del_texto_quedan_en_su_sitio() (+6 more)

### Community 3 - "Formularios Web y Dependencias"
Cohesion: 0.06
Nodes (43): fastapi, jinja2, openpyxl 3.1.5, pandas 3.0.3, PyMySQL, python-multipart, SQLAlchemy, streamlit 1.60.0 (+35 more)

### Community 4 - "test_indicadores.py"
Cohesion: 0.11
Nodes (9): _accion(), _fila(), test_accion_sugerida(), test_demandada_sin_proyeccion(), test_nombre_del_archivo(), test_por_encima_y_por_debajo(), test_por_molecula(), test_proyectada_sin_demanda() (+1 more)

### Community 5 - "indicadores/exportar.py"
Cohesion: 0.11
Nodes (20): limpiar_df(), _explicar(), _celda(), exportar(), hoja_detalle(), hoja_moleculas(), hoja_oportunidades(), hoja_resumen() (+12 more)

### Community 6 - "Configuracion de Graphify"
Cohesion: 0.31
Nodes (3): graphify skill (.claude/skills/graphify/SKILL.md), /graphify trigger, graphify-out knowledge graph

### Community 7 - "calidad/rutas.py"
Cohesion: 0.11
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

### Community 12 - "db.py"
Cohesion: 0.22
Nodes (8): test_la_proyeccion_y_el_reparto_excluyen_los_documentos_AA(), consultar_abastecimiento(), consultar_dispensacion(), consultar_real_dispensacion(), consultar_real_distribucion(), consultar_remisiones(), get_engine(), periodos_cargados()

### Community 13 - "top"
Cohesion: 0.50
Nodes (3): test_top_corta_en_n(), test_top_por_canal_y_direccion(), top()

### Community 14 - "base"
Cohesion: 0.20
Nodes (4): base(), libro(), pantalla(), resultado()

### Community 15 - "menu.py"
Cohesion: 0.60
Nodes (3): compras_pagina(), home(), inventarios_pagina()

### Community 16 - "test_mejor_opcion.py"
Cohesion: 0.20
Nodes (5): _codigos_opciones(), test_fomag_solo_con_codigos_del_contrato(), test_necesidad_es_neps_mas_fomag(), test_no_ofrece_descontinuados_ni_invima_excluido(), test_sin_contrato_fomag_da_error()

### Community 17 - "conftest.py"
Cohesion: 0.05
Nodes (32): abastecimiento(), _abrir(), correr_abastecimiento(), correr_mejor_opcion(), correr_proyeccion(), _faltan(), hojas_del_excel(), mc() (+24 more)

### Community 19 - "indicadores/entradas.py"
Cohesion: 0.17
Nodes (9): test_proyeccion_deja_la_molecula_como_texto(), test_proyeccion_trae_las_columnas_del_indicador(), test_real_consulta_los_periodos_del_mes(), test_real_excluye_lo_que_no_cuenta(), _codigo(), _excluidas(), leer_proyeccion(), _por_codigo() (+1 more)

### Community 20 - "test_proyeccion.py"
Cohesion: 0.15
Nodes (10): hojas_proyeccion(), comparar_con_foto(), test_igual_a_la_foto(), test_igual_a_la_foto(), test_consumo_3_meses_cuadra_con_la_fuente(), test_homologado_igual_a_cubierto_por_molecula(), test_igual_a_la_foto(), test_no_presta_mas_de_su_sobrante() (+2 more)

### Community 22 - "_calcular"
Cohesion: 0.25
Nodes (8): _calcular(), _proyeccion_excel(), test_calcular_muestra_el_resumen_y_descarga(), test_mes_evaluado_es_el_mes_anterior(), test_mes_sin_cerrar_da_error(), test_pagina_trae_el_mes_anterior(), test_proyeccion_sin_columnas_da_error(), mes_evaluado()

### Community 24 - "analisis.py"
Cohesion: 0.19
Nodes (7): test_oportunidades(), test_oportunidades_sin_documentos_aa(), _cuantos(), oportunidades(), _parte(), _pct(), _und()

### Community 27 - "proyeccion/rutas.py"
Cohesion: 0.05
Nodes (37): contrato(), maestro(), abastecimiento_consumo(), abastecimiento_pagina(), reparto_pagina(), leer_con_encabezado(), codigos_fomag_desde_archivo(), _cum_y_expediente() (+29 more)

## Ambiguous Edges - Review These
- `resultado.html` → `GET /dashboard/{id}`  [AMBIGUOUS]
  templates/proyeccion.html · relation: references

## Knowledge Gaps
- **10 isolated node(s):** `pandas 3.0.3`, `streamlit 1.60.0`, `GET /abastecimiento/consumo`, `seccion template variable`, `GET /rotacion/{tipo}` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 196 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProyeccionProcessor` connect `ProyeccionProcessor` to `abastecimiento/motor.py`, `indicadores/exportar.py`, `test_abastecimiento.py`, `conftest.py`, `proyeccion/rutas.py`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `ProyeccionProcessor` (e.g. with `rotacion_por_punto()` and `calcular_mejor_opcion()`) actually correct?**
  _`ProyeccionProcessor` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `pandas 3.0.3`, `streamlit 1.60.0`, `GET /abastecimiento/consumo` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `abastecimiento/motor.py` be split into smaller, more focused modules?**
  _Cohesion score 0.061828952239911146 - nodes in this community are weakly interconnected._
- **Why does `leer_csv_pipe()` connect `leer_csv_pipe` to `test_mejor_opcion.py`, `abastecimiento/motor.py`, `proyeccion/rutas.py`, `_unir_en_columnas`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `leer_csv_pipe()` (e.g. with `test_el_aviso_llega_a_la_casilla()` and `abastecimiento_reparto()`) actually correct?**
  _`leer_csv_pipe()` has 4 INFERRED edges - model-reasoned connections that need verification._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `resultado.html` and `GET /dashboard/{id}`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._