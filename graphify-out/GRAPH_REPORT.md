# Graph Report - Motor_BI  (2026-12-15)

## Corpus Check
- 40 files · ~23,742 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 1, .css 1)

## Summary
- 345 nodes · 799 edges · 11 communities (10 shown, 1 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 41 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7b9d1b18`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- abastecimiento/motor.py
- ProyeccionProcessor
- API Web y Consultas BD
- Formularios Web y Dependencias
- motor.py
- exportar.py
- Configuracion de Graphify
- calidad/rutas.py
- conftest.py
- menu.py

## God Nodes (most connected - your core abstractions)
1. `ProyeccionProcessor` - 43 edges
2. `generar_abastecimiento()` - 20 edges
3. `abastecimiento_reparto()` - 20 edges
4. `generar()` - 12 edges
5. `generar_mejor_opcion()` - 11 edges
6. `mejor_opcion_generar()` - 11 edges
7. `cargar_codigos_fomag()` - 11 edges
8. `correr_proyeccion()` - 10 edges
9. `dashboard()` - 10 edges
10. `leer_csv_pipe()` - 10 edges

## Surprising Connections (you probably didn't know these)
- `openpyxl 3.1.5` --conceptually_related_to--> `Proyeccion upload form`  [INFERRED]
  requerimientos.txt → templates/proyeccion.html
- `xlrd 2.0.2` --conceptually_related_to--> `Proyeccion upload form`  [INFERRED]
  requerimientos.txt → templates/proyeccion.html
- `correr_proyeccion()` --calls--> `cargar_codigos_fomag()`  [EXTRACTED]
  Pruebas/conftest.py → Scripts/proyeccion/carga.py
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

## Communities (11 total, 1 thin omitted)

### Community 0 - "abastecimiento/motor.py"
Cohesion: 0.08
Nodes (33): dias_guarda_desde_proyeccion(), filtrar_fomag_sin_contrato(), info_producto_desde_maestro(), lotes_repartibles_desde_archivo(), molecula_por_codigo(), obtener_unidades_redondeo(), pedidos_canal_desde_proyeccion(), pendientes_desde_archivo() (+25 more)

### Community 1 - "ProyeccionProcessor"
Cohesion: 0.07
Nodes (4): main(), ProyeccionProcessor, cubrir(), suma_mol()

### Community 2 - "API Web y Consultas BD"
Cohesion: 0.08
Nodes (27): abastecimiento_consumo(), abastecimiento_pagina(), reparto_pagina(), consultar_abastecimiento(), consultar_dispensacion(), consultar_remisiones(), get_engine(), periodos_cargados() (+19 more)

### Community 3 - "Formularios Web y Dependencias"
Cohesion: 0.06
Nodes (43): fastapi, jinja2, openpyxl 3.1.5, pandas 3.0.3, PyMySQL, python-multipart, SQLAlchemy, streamlit 1.60.0 (+35 more)

### Community 4 - "motor.py"
Cohesion: 0.15
Nodes (11): calcular_mejor_opcion(), candidatos(), _cod(), _empates(), exportar(), _fila(), generar_mejor_opcion(), lp_desde_archivo() (+3 more)

### Community 5 - "exportar.py"
Cohesion: 0.14
Nodes (9): limpiar_df(), etiqueta_mes(), _cols_pendientes(), construir_hojas(), _descripcion_columna(), exportar_excel(), colorear_encabezados(), _escribir() (+1 more)

### Community 6 - "Configuracion de Graphify"
Cohesion: 0.31
Nodes (3): graphify skill (.claude/skills/graphify/SKILL.md), /graphify trigger, graphify-out knowledge graph

### Community 7 - "calidad/rutas.py"
Cohesion: 0.11
Nodes (24): armar_equipos(), armar_lectura(), contar(), estado_equipos(), estado_general(), evaluar(), jornada_actual(), _o_na() (+16 more)

### Community 8 - "conftest.py"
Cohesion: 0.15
Nodes (10): _abrir(), correr_proyeccion(), mc(), proyeccion(), test_consumo_3_meses_cuadra_con_la_fuente(), test_homologado_igual_a_cubierto_por_molecula(), test_igual_a_la_foto(), test_no_presta_mas_de_su_sobrante() (+2 more)

### Community 10 - "menu.py"
Cohesion: 0.60
Nodes (3): compras_pagina(), home(), inventarios_pagina()

## Ambiguous Edges - Review These
- `resultado.html` → `GET /dashboard/{id}`  [AMBIGUOUS]
  templates/proyeccion.html · relation: references

## Knowledge Gaps
- **10 isolated node(s):** `pandas 3.0.3`, `streamlit 1.60.0`, `GET /abastecimiento/consumo`, `seccion template variable`, `GET /rotacion/{tipo}` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 86 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProyeccionProcessor` connect `ProyeccionProcessor` to `abastecimiento/motor.py`, `API Web y Consultas BD`, `motor.py`, `exportar.py`, `conftest.py`?**
  _High betweenness centrality (0.196) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `ProyeccionProcessor` (e.g. with `rotacion_por_punto()` and `calcular_mejor_opcion()`) actually correct?**
  _`ProyeccionProcessor` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `pandas 3.0.3`, `streamlit 1.60.0`, `GET /abastecimiento/consumo` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `abastecimiento/motor.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08458646616541353 - nodes in this community are weakly interconnected._
- **Why does `generar()` connect `API Web y Consultas BD` to `ProyeccionProcessor`, `exportar.py`, `calidad/rutas.py`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Should `ProyeccionProcessor` be split into smaller, more focused modules?**
  _Cohesion score 0.07358156028368794 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `resultado.html` and `GET /dashboard/{id}`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._