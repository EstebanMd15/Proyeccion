# Graph Report - Motor_BI  (2026-12-21)

## Corpus Check
- 54 files · ~31,279 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 1, .css 1)

## Summary
- 562 nodes · 1260 edges · 20 communities (18 shown, 2 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 71 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4eec0402`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- abastecimiento/motor.py
- ProyeccionProcessor
- API Web y Consultas BD
- Formularios Web y Dependencias
- test_indicadores.py
- indicadores/exportar.py
- Configuracion de Graphify
- calidad/rutas.py
- test_abastecimiento.py
- indicadores/motor.py
- test_abastecimiento.py
- test_consumos.py
- db.py
- base
- menu.py
- leer_proyeccion
- proyeccion/rutas.py
- indicadores/entradas.py

## God Nodes (most connected - your core abstractions)
1. `ProyeccionProcessor` - 43 edges
2. `leer_csv_pipe()` - 27 edges
3. `abastecimiento_reparto()` - 26 edges
4. `cargar_datos()` - 22 edges
5. `generar_abastecimiento()` - 20 edges
6. `subir()` - 18 edges
7. `Revision` - 17 edges
8. `mejor_opcion_generar()` - 13 edges
9. `generar()` - 12 edges
10. `comparar_con_foto()` - 11 edges

## Surprising Connections (you probably didn't know these)
- `base()` --indirect_call--> `consumos()`  [INFERRED]
  Pruebas/test_consumos.py → Scripts/proyeccion/rutas.py
- `test_nivel_en_el_limite()` --calls--> `nivel()`  [EXTRACTED]
  Pruebas/test_indicadores.py → Scripts/indicadores/motor.py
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

## Communities (20 total, 2 thin omitted)

### Community 0 - "abastecimiento/motor.py"
Cohesion: 0.06
Nodes (38): test_toda_la_necesidad_de_la_proyeccion_queda_en_el_archivo(), dias_guarda_desde_proyeccion(), filtrar_fomag_sin_contrato(), info_producto_desde_maestro(), lotes_repartibles_desde_archivo(), molecula_por_codigo(), obtener_unidades_redondeo(), pedidos_canal_desde_proyeccion() (+30 more)

### Community 1 - "ProyeccionProcessor"
Cohesion: 0.07
Nodes (4): main(), ProyeccionProcessor, cubrir(), suma_mol()

### Community 2 - "API Web y Consultas BD"
Cohesion: 0.06
Nodes (31): hojas_proyeccion(), comparar_con_foto(), test_igual_a_la_foto(), csv_mantis(), test_archivo_sano_no_repara_nada(), test_columna_de_texto_que_no_existe(), test_cuenta_las_filas_reparadas(), test_el_aviso_llega_a_la_casilla() (+23 more)

### Community 3 - "Formularios Web y Dependencias"
Cohesion: 0.06
Nodes (43): fastapi, jinja2, openpyxl 3.1.5, pandas 3.0.3, PyMySQL, python-multipart, SQLAlchemy, streamlit 1.60.0 (+35 more)

### Community 4 - "test_indicadores.py"
Cohesion: 0.16
Nodes (6): _fila(), test_demandada_sin_proyeccion(), test_nivel_en_el_limite(), test_por_encima_y_por_debajo(), test_por_molecula(), test_proyectada_sin_demanda()

### Community 5 - "indicadores/exportar.py"
Cohesion: 0.11
Nodes (19): test_nombre_del_archivo(), limpiar_df(), _celda(), exportar(), hoja_detalle(), hoja_moleculas(), hoja_resumen(), _nivel() (+11 more)

### Community 6 - "Configuracion de Graphify"
Cohesion: 0.31
Nodes (3): graphify skill (.claude/skills/graphify/SKILL.md), /graphify trigger, graphify-out knowledge graph

### Community 7 - "calidad/rutas.py"
Cohesion: 0.10
Nodes (24): armar_equipos(), armar_lectura(), contar(), estado_equipos(), estado_general(), evaluar(), jornada_actual(), _o_na() (+16 more)

### Community 8 - "test_abastecimiento.py"
Cohesion: 0.16
Nodes (11): calcular_mejor_opcion(), candidatos(), _cod(), _empates(), exportar(), _fila(), generar_mejor_opcion(), lp_desde_archivo() (+3 more)

### Community 10 - "indicadores/motor.py"
Cohesion: 0.21
Nodes (7): evaluar(), indicadores(), nivel(), por_molecula(), por_tecnologia(), _razon(), resumen()

### Community 11 - "test_abastecimiento.py"
Cohesion: 0.19
Nodes (9): _bodegas(), test_global_tiene_todas_las_bodegas_de_config(), test_no_hay_cantidades_negativas(), test_pesos_suman_100(), test_repartido_igual_en_todas_las_hojas(), test_sin_contrato_fomag_da_error(), test_sugerido_es_solo_sugerido_mas_solo_pendiente(), test_total_control_es_la_suma_de_las_bodegas() (+1 more)

### Community 12 - "test_consumos.py"
Cohesion: 0.05
Nodes (31): abastecimiento(), _abrir(), correr_abastecimiento(), correr_mejor_opcion(), correr_proyeccion(), _faltan(), hojas_del_excel(), mc() (+23 more)

### Community 13 - "db.py"
Cohesion: 0.39
Nodes (7): consultar_abastecimiento(), consultar_dispensacion(), consultar_real_dispensacion(), consultar_real_distribucion(), consultar_remisiones(), get_engine(), periodos_cargados()

### Community 14 - "base"
Cohesion: 0.29
Nodes (3): base(), libro(), resultado()

### Community 15 - "menu.py"
Cohesion: 0.60
Nodes (3): compras_pagina(), home(), inventarios_pagina()

### Community 16 - "leer_proyeccion"
Cohesion: 0.50
Nodes (3): test_proyeccion_deja_la_molecula_como_texto(), test_proyeccion_trae_las_columnas_del_indicador(), leer_proyeccion()

### Community 18 - "proyeccion/rutas.py"
Cohesion: 0.07
Nodes (27): contrato(), maestro(), abastecimiento_consumo(), abastecimiento_pagina(), reparto_pagina(), leer_con_encabezado(), codigos_fomag_desde_archivo(), _cum_y_expediente() (+19 more)

### Community 19 - "indicadores/entradas.py"
Cohesion: 0.18
Nodes (8): test_mes_evaluado_es_el_mes_anterior(), test_real_consulta_los_periodos_del_mes(), test_real_excluye_lo_que_no_cuenta(), _codigo(), _excluidas(), mes_evaluado(), _por_codigo(), real_del_mes()

## Ambiguous Edges - Review These
- `resultado.html` → `GET /dashboard/{id}`  [AMBIGUOUS]
  templates/proyeccion.html · relation: references

## Knowledge Gaps
- **10 isolated node(s):** `pandas 3.0.3`, `streamlit 1.60.0`, `GET /abastecimiento/consumo`, `seccion template variable`, `GET /rotacion/{tipo}` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 170 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProyeccionProcessor` connect `ProyeccionProcessor` to `abastecimiento/motor.py`, `indicadores/exportar.py`, `test_abastecimiento.py`, `test_consumos.py`, `proyeccion/rutas.py`?**
  _High betweenness centrality (0.133) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `ProyeccionProcessor` (e.g. with `rotacion_por_punto()` and `calcular_mejor_opcion()`) actually correct?**
  _`ProyeccionProcessor` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `pandas 3.0.3`, `streamlit 1.60.0`, `GET /abastecimiento/consumo` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `abastecimiento/motor.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06455399061032864 - nodes in this community are weakly interconnected._
- **Why does `leer_csv_pipe()` connect `API Web y Consultas BD` to `abastecimiento/motor.py`, `proyeccion/rutas.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `leer_csv_pipe()` (e.g. with `test_el_aviso_llega_a_la_casilla()` and `abastecimiento_reparto()`) actually correct?**
  _`leer_csv_pipe()` has 4 INFERRED edges - model-reasoned connections that need verification._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `resultado.html` and `GET /dashboard/{id}`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._