# Graph Report - Motor_BI  (2026-12-21)

## Corpus Check
- 53 files · ~30,084 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 1, .css 1)

## Summary
- 538 nodes · 1206 edges · 14 communities (13 shown, 1 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 71 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `bf7b07ed`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- abastecimiento/motor.py
- ProyeccionProcessor
- API Web y Consultas BD
- Formularios Web y Dependencias
- exportar.py
- Configuracion de Graphify
- calidad/rutas.py
- test_abastecimiento.py
- pandas
- test_abastecimiento.py
- test_consumos.py
- proyeccion/rutas.py
- test_indicadores.py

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

## Communities (14 total, 1 thin omitted)

### Community 0 - "abastecimiento/motor.py"
Cohesion: 0.06
Nodes (38): test_toda_la_necesidad_de_la_proyeccion_queda_en_el_archivo(), dias_guarda_desde_proyeccion(), filtrar_fomag_sin_contrato(), info_producto_desde_maestro(), lotes_repartibles_desde_archivo(), molecula_por_codigo(), obtener_unidades_redondeo(), pedidos_canal_desde_proyeccion() (+30 more)

### Community 1 - "ProyeccionProcessor"
Cohesion: 0.07
Nodes (5): main(), _valorizar_estado(), ProyeccionProcessor, cubrir(), suma_mol()

### Community 2 - "API Web y Consultas BD"
Cohesion: 0.08
Nodes (24): comparar_con_foto(), test_igual_a_la_foto(), csv_mantis(), test_archivo_sano_no_repara_nada(), test_columna_de_texto_que_no_existe(), test_cuenta_las_filas_reparadas(), test_el_aviso_llega_a_la_casilla(), test_fila_corta_queda_vacia_al_final() (+16 more)

### Community 3 - "Formularios Web y Dependencias"
Cohesion: 0.06
Nodes (43): fastapi, jinja2, openpyxl 3.1.5, pandas 3.0.3, PyMySQL, python-multipart, SQLAlchemy, streamlit 1.60.0 (+35 more)

### Community 5 - "exportar.py"
Cohesion: 0.18
Nodes (8): limpiar_df(), _explicar(), _cols_pendientes(), construir_hojas(), _descripcion_columna(), exportar_excel(), colorear_encabezados(), _escribir()

### Community 6 - "Configuracion de Graphify"
Cohesion: 0.31
Nodes (3): graphify skill (.claude/skills/graphify/SKILL.md), /graphify trigger, graphify-out knowledge graph

### Community 7 - "calidad/rutas.py"
Cohesion: 0.11
Nodes (24): armar_equipos(), armar_lectura(), contar(), estado_equipos(), estado_general(), evaluar(), jornada_actual(), _o_na() (+16 more)

### Community 8 - "test_abastecimiento.py"
Cohesion: 0.15
Nodes (11): calcular_mejor_opcion(), candidatos(), _cod(), _empates(), exportar(), _fila(), generar_mejor_opcion(), lp_desde_archivo() (+3 more)

### Community 10 - "pandas"
Cohesion: 0.09
Nodes (15): abastecimiento(), correr_abastecimiento(), correr_mejor_opcion(), correr_proyeccion(), hojas_del_excel(), hojas_proyeccion(), mc(), mejor_opcion() (+7 more)

### Community 11 - "test_abastecimiento.py"
Cohesion: 0.19
Nodes (9): _bodegas(), test_global_tiene_todas_las_bodegas_de_config(), test_no_hay_cantidades_negativas(), test_pesos_suman_100(), test_repartido_igual_en_todas_las_hojas(), test_sin_contrato_fomag_da_error(), test_sugerido_es_solo_sugerido_mas_solo_pendiente(), test_total_control_es_la_suma_de_las_bodegas() (+1 more)

### Community 12 - "test_consumos.py"
Cohesion: 0.07
Nodes (23): _abrir(), _faltan(), subir(), base(), test_avisa_los_meses_sin_datos(), test_carga_igual_con_la_tabla_de_la_base_que_con_el_archivo(), test_consulta_mes_por_mes(), test_desde_despues_de_hasta_da_error() (+15 more)

### Community 18 - "proyeccion/rutas.py"
Cohesion: 0.06
Nodes (29): contrato(), maestro(), abastecimiento_consumo(), abastecimiento_pagina(), reparto_pagina(), leer_con_encabezado(), codigos_fomag_desde_archivo(), _cum_y_expediente() (+21 more)

### Community 19 - "test_indicadores.py"
Cohesion: 0.05
Nodes (31): base(), _fila(), resultado(), test_demandada_sin_proyeccion(), test_mes_evaluado_es_el_mes_anterior(), test_por_encima_y_por_debajo(), test_por_molecula(), test_proyeccion_trae_las_columnas_del_indicador() (+23 more)

## Ambiguous Edges - Review These
- `resultado.html` → `GET /dashboard/{id}`  [AMBIGUOUS]
  templates/proyeccion.html · relation: references

## Knowledge Gaps
- **10 isolated node(s):** `pandas 3.0.3`, `streamlit 1.60.0`, `GET /abastecimiento/consumo`, `seccion template variable`, `GET /rotacion/{tipo}` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 163 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProyeccionProcessor` connect `ProyeccionProcessor` to `abastecimiento/motor.py`, `exportar.py`, `test_abastecimiento.py`, `pandas`, `proyeccion/rutas.py`?**
  _High betweenness centrality (0.138) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `ProyeccionProcessor` (e.g. with `rotacion_por_punto()` and `calcular_mejor_opcion()`) actually correct?**
  _`ProyeccionProcessor` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `pandas 3.0.3`, `streamlit 1.60.0`, `GET /abastecimiento/consumo` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `abastecimiento/motor.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06219918548685672 - nodes in this community are weakly interconnected._
- **Why does `leer_csv_pipe()` connect `API Web y Consultas BD` to `abastecimiento/motor.py`, `proyeccion/rutas.py`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `leer_csv_pipe()` (e.g. with `test_el_aviso_llega_a_la_casilla()` and `abastecimiento_reparto()`) actually correct?**
  _`leer_csv_pipe()` has 4 INFERRED edges - model-reasoned connections that need verification._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `resultado.html` and `GET /dashboard/{id}`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._