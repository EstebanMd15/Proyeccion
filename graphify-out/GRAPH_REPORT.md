# Graph Report - Motor_BI  (2026-12-17)

## Corpus Check
- 45 files · ~25,751 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 1, .css 1)

## Summary
- 419 nodes · 947 edges · 18 communities (15 shown, 3 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 48 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `73302070`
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
- test_abastecimiento.py
- menu.py
- conftest.py
- test_proyeccion.py
- test_validacion.py
- Revision
- proyeccion
- comparar_con_foto

## God Nodes (most connected - your core abstractions)
1. `ProyeccionProcessor` - 43 edges
2. `generar_abastecimiento()` - 20 edges
3. `abastecimiento_reparto()` - 20 edges
4. `cargar_datos()` - 19 edges
5. `comparar_con_foto()` - 11 edges
6. `leer_csv_pipe()` - 11 edges
7. `codigos_fomag_desde_archivo()` - 11 edges
8. `generar_mejor_opcion()` - 11 edges
9. `mejor_opcion_generar()` - 11 edges
10. `generar()` - 11 edges

## Surprising Connections (you probably didn't know these)
- `openpyxl 3.1.5` --conceptually_related_to--> `Proyeccion upload form`  [INFERRED]
  requerimientos.txt → templates/proyeccion.html
- `xlrd 2.0.2` --conceptually_related_to--> `Proyeccion upload form`  [INFERRED]
  requerimientos.txt → templates/proyeccion.html
- `correr_proyeccion()` --calls--> `cargar_datos()`  [EXTRACTED]
  Pruebas/conftest.py → Scripts/proyeccion/carga.py
- `correr_proyeccion()` --calls--> `ProyeccionProcessor`  [EXTRACTED]
  Pruebas/conftest.py → Scripts/proyeccion/motor.py
- `hojas_proyeccion()` --calls--> `construir_hojas()`  [EXTRACTED]
  Pruebas/conftest.py → Scripts/proyeccion/exportar.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Period selector and consumo download pages** — templates_abastecimiento_consumo, templates_consumos, templates_abastecimiento_consumo_endpoint_rotacion_periodos [EXTRACTED 1.00]
- **Generated Excel files feeding the reparto form** — templates_abastecimiento_consumo_descargarconsumoabastecimiento, templates_proyeccion_submit_handler, templates_reparto_archivos_requeridos, templates_reparto_endpoint_abastecimiento_reparto [INFERRED 0.85]
- **Module navigation from home to Compras and Inventarios sections** — templates_home, templates_compras, templates_inventarios, templates_base_topbar_nav [INFERRED 0.95]

## Communities (18 total, 3 thin omitted)

### Community 0 - "abastecimiento/motor.py"
Cohesion: 0.08
Nodes (35): test_necesidad_es_neps_mas_fomag(), test_toda_la_necesidad_de_la_proyeccion_queda_en_el_archivo(), dias_guarda_desde_proyeccion(), filtrar_fomag_sin_contrato(), info_producto_desde_maestro(), lotes_repartibles_desde_archivo(), molecula_por_codigo(), obtener_unidades_redondeo() (+27 more)

### Community 1 - "ProyeccionProcessor"
Cohesion: 0.07
Nodes (6): calcular_mejor_opcion(), main(), _valorizar_estado(), ProyeccionProcessor, cubrir(), suma_mol()

### Community 2 - "API Web y Consultas BD"
Cohesion: 0.07
Nodes (31): _codigos_opciones(), contrato(), maestro(), test_fomag_solo_con_codigos_del_contrato(), test_no_ofrece_descontinuados_ni_invima_excluido(), abastecimiento_consumo(), abastecimiento_pagina(), reparto_pagina() (+23 more)

### Community 3 - "Formularios Web y Dependencias"
Cohesion: 0.06
Nodes (43): fastapi, jinja2, openpyxl 3.1.5, pandas 3.0.3, PyMySQL, python-multipart, SQLAlchemy, streamlit 1.60.0 (+35 more)

### Community 4 - "motor.py"
Cohesion: 0.16
Nodes (10): candidatos(), _cod(), _empates(), exportar(), _fila(), generar_mejor_opcion(), lp_desde_archivo(), _molecula() (+2 more)

### Community 5 - "exportar.py"
Cohesion: 0.15
Nodes (8): limpiar_df(), etiqueta_mes(), _cols_pendientes(), construir_hojas(), _descripcion_columna(), exportar_excel(), colorear_encabezados(), _escribir()

### Community 6 - "Configuracion de Graphify"
Cohesion: 0.31
Nodes (3): graphify skill (.claude/skills/graphify/SKILL.md), /graphify trigger, graphify-out knowledge graph

### Community 7 - "calidad/rutas.py"
Cohesion: 0.11
Nodes (24): armar_equipos(), armar_lectura(), contar(), estado_equipos(), estado_general(), evaluar(), jornada_actual(), _o_na() (+16 more)

### Community 8 - "test_abastecimiento.py"
Cohesion: 0.21
Nodes (8): _bodegas(), test_global_tiene_todas_las_bodegas_de_config(), test_no_hay_cantidades_negativas(), test_pesos_suman_100(), test_repartido_igual_en_todas_las_hojas(), test_sugerido_es_solo_sugerido_mas_solo_pendiente(), test_total_control_es_la_suma_de_las_bodegas(), _zonas()

### Community 10 - "menu.py"
Cohesion: 0.60
Nodes (3): compras_pagina(), home(), inventarios_pagina()

### Community 11 - "conftest.py"
Cohesion: 0.16
Nodes (7): abastecimiento(), correr_abastecimiento(), correr_mejor_opcion(), hojas_del_excel(), subir(), test_sin_contrato_fomag_da_error(), test_sin_contrato_fomag_da_error()

### Community 12 - "test_proyeccion.py"
Cohesion: 0.21
Nodes (8): correr_proyeccion(), hojas_proyeccion(), test_consumo_3_meses_cuadra_con_la_fuente(), test_homologado_igual_a_cubierto_por_molecula(), test_igual_a_la_foto(), test_no_presta_mas_de_su_sobrante(), test_sin_contrato_fomag_da_error(), test_total_es_dispensacion_mas_remisiones()

### Community 13 - "test_validacion.py"
Cohesion: 0.24
Nodes (5): _abrir(), _faltan(), _problemas(), test_proyeccion_todas_las_casillas_avisan(), test_proyeccion_valorizados_cambiados()

### Community 15 - "proyeccion"
Cohesion: 0.29
Nodes (3): mc(), mejor_opcion(), proyeccion()

### Community 16 - "comparar_con_foto"
Cohesion: 0.33
Nodes (3): comparar_con_foto(), test_igual_a_la_foto(), test_igual_a_la_foto()

## Ambiguous Edges - Review These
- `resultado.html` → `GET /dashboard/{id}`  [AMBIGUOUS]
  templates/proyeccion.html · relation: references

## Knowledge Gaps
- **10 isolated node(s):** `pandas 3.0.3`, `streamlit 1.60.0`, `GET /abastecimiento/consumo`, `seccion template variable`, `GET /rotacion/{tipo}` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 119 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProyeccionProcessor` connect `ProyeccionProcessor` to `abastecimiento/motor.py`, `API Web y Consultas BD`, `motor.py`, `exportar.py`, `conftest.py`, `test_proyeccion.py`?**
  _High betweenness centrality (0.169) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `ProyeccionProcessor` (e.g. with `rotacion_por_punto()` and `calcular_mejor_opcion()`) actually correct?**
  _`ProyeccionProcessor` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `pandas 3.0.3`, `streamlit 1.60.0`, `GET /abastecimiento/consumo` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `abastecimiento/motor.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07890122735242548 - nodes in this community are weakly interconnected._
- **Why does `cargar_datos()` connect `API Web y Consultas BD` to `abastecimiento/motor.py`, `ProyeccionProcessor`, `exportar.py`, `conftest.py`, `test_proyeccion.py`, `test_validacion.py`, `Revision`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Should `ProyeccionProcessor` be split into smaller, more focused modules?**
  _Cohesion score 0.06901960784313725 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `resultado.html` and `GET /dashboard/{id}`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._