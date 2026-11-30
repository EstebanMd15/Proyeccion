# Graph Report - Proyeccion  (2026-11-30)

## Corpus Check
- 27 files · ~22,177 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 1, .toml 1, .css 1)

## Summary
- 305 nodes · 665 edges · 10 communities (9 shown, 1 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 39 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `378d111e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- abastecimiento/motor.py
- Motor de Proyeccion de Compras
- API Web y Consultas BD
- Formularios Web y Dependencias
- motor.py
- Configuracion de Graphify
- calidad_temp.py
- main.py
- menu.py

## God Nodes (most connected - your core abstractions)
1. `ProyeccionProcessor` - 37 edges
2. `abastecimiento_reparto()` - 20 edges
3. `generar_abastecimiento()` - 19 edges
4. `generar_mejor_opcion()` - 11 edges
5. `mejor_opcion_generar()` - 11 edges
6. `generar()` - 11 edges
7. `dashboard()` - 10 edges
8. `leer_csv_pipe()` - 9 edges
9. `respuesta_excel()` - 9 edges
10. `exportar_excel()` - 9 edges

## Surprising Connections (you probably didn't know these)
- `openpyxl 3.1.5` --conceptually_related_to--> `Proyeccion upload form`  [INFERRED]
  requerimientos.txt → templates/proyeccion.html
- `xlrd 2.0.2` --conceptually_related_to--> `Proyeccion upload form`  [INFERRED]
  requerimientos.txt → templates/proyeccion.html
- `python-multipart` --conceptually_related_to--> `Proyeccion upload form`  [INFERRED]
  requerimientos.txt → templates/proyeccion.html
- `python-multipart` --conceptually_related_to--> `Reparto upload form`  [INFERRED]
  requerimientos.txt → templates/reparto.html
- `fastapi` --conceptually_related_to--> `POST /generar`  [INFERRED]
  requerimientos.txt → templates/proyeccion.html

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Period selector and consumo download pages** — templates_abastecimiento_consumo, templates_consumos, templates_abastecimiento_consumo_endpoint_rotacion_periodos [EXTRACTED 1.00]
- **Generated Excel files feeding the reparto form** — templates_abastecimiento_consumo_descargarconsumoabastecimiento, templates_proyeccion_submit_handler, templates_reparto_archivos_requeridos, templates_reparto_endpoint_abastecimiento_reparto [INFERRED 0.85]
- **Module navigation from home to Compras and Inventarios sections** — templates_home, templates_compras, templates_inventarios, templates_base_topbar_nav [INFERRED 0.95]

## Communities (10 total, 1 thin omitted)

### Community 0 - "abastecimiento/motor.py"
Cohesion: 0.08
Nodes (35): asignar_lotes(), calcular_disponible(), calcular_pesos(), construir_matriz(), construir_matriz_transito(), construir_reservas(), cubrir_faltante_molecula(), descontar_enviado() (+27 more)

### Community 1 - "Motor de Proyeccion de Compras"
Cohesion: 0.08
Nodes (4): main(), _valorizar_estado(), calcular_mejor_opcion(), ProyeccionProcessor

### Community 2 - "API Web y Consultas BD"
Cohesion: 0.09
Nodes (23): abastecimiento_consumo(), abastecimiento_pagina(), reparto_pagina(), codigos_fomag_desde_archivo(), _cum_y_expediente(), medicamentos_comerciales(), respuesta_excel(), respuesta_excel_df() (+15 more)

### Community 3 - "Formularios Web y Dependencias"
Cohesion: 0.06
Nodes (43): fastapi, jinja2, openpyxl 3.1.5, pandas 3.0.3, PyMySQL, python-multipart, SQLAlchemy, streamlit 1.60.0 (+35 more)

### Community 4 - "motor.py"
Cohesion: 0.16
Nodes (10): candidatos(), _cod(), _empates(), exportar(), _fila(), generar_mejor_opcion(), lp_desde_archivo(), _molecula() (+2 more)

### Community 6 - "Configuracion de Graphify"
Cohesion: 0.31
Nodes (3): graphify skill (.claude/skills/graphify/SKILL.md), /graphify trigger, graphify-out knowledge graph

### Community 7 - "calidad_temp.py"
Cohesion: 0.10
Nodes (24): armar_equipos(), armar_lectura(), contar(), dashboard(), equipos_guardar(), equipos_pagina(), estado_equipos(), estado_general() (+16 more)

### Community 8 - "main.py"
Cohesion: 0.15
Nodes (8): limpiar_df(), etiqueta_mes(), _cols_pendientes(), construir_hojas(), _descripcion_columna(), exportar_excel(), colorear_encabezados(), _escribir()

### Community 10 - "menu.py"
Cohesion: 0.60
Nodes (3): compras_pagina(), home(), inventarios_pagina()

## Ambiguous Edges - Review These
- `resultado.html` → `GET /dashboard/{id}`  [AMBIGUOUS]
  templates/proyeccion.html · relation: references

## Knowledge Gaps
- **10 isolated node(s):** `pandas 3.0.3`, `streamlit 1.60.0`, `GET /abastecimiento/consumo`, `seccion template variable`, `GET /rotacion/{tipo}` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 78 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProyeccionProcessor` connect `Motor de Proyeccion de Compras` to `main.py`, `API Web y Consultas BD`, `motor.py`?**
  _High betweenness centrality (0.175) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `ProyeccionProcessor` (e.g. with `_valorizar_estado()` and `calcular_mejor_opcion()`) actually correct?**
  _`ProyeccionProcessor` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `pandas 3.0.3`, `streamlit 1.60.0`, `GET /abastecimiento/consumo` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `abastecimiento/motor.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08106219426974144 - nodes in this community are weakly interconnected._
- **Why does `calcular_mejor_opcion()` connect `Motor de Proyeccion de Compras` to `abastecimiento/motor.py`, `motor.py`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Should `Motor de Proyeccion de Compras` be split into smaller, more focused modules?**
  _Cohesion score 0.07777777777777778 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `resultado.html` and `GET /dashboard/{id}`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._