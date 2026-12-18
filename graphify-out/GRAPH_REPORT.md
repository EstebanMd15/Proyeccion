# Graph Report - hopeful-bhaskara-0ebc3c  (2026-12-18)

## Corpus Check
- 48 files · ~28,484 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 2, .css 1)

## Summary
- 486 nodes · 1104 edges · 23 communities (20 shown, 3 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 67 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1b50cc61`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- abastecimiento/motor.py
- ProyeccionProcessor
- leer_csv_pipe
- requerimientos.txt
- pandas
- proyeccion/exportar.py
- CLAUDE.md
- calidad/rutas.py
- mejor_opcion/motor.py
- conftest.py
- test_mejor_opcion.py
- test_validacion.py
- cargar_datos
- test_consumos.py
- test_proyeccion.py
- Revision
- abastecimiento/rutas.py
- proyeccion/rutas.py
- db.py
- menu.py
- base
- mejor_opcion_pagina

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

## Communities (23 total, 3 thin omitted)

### Community 0 - "abastecimiento/motor.py"
Cohesion: 0.11
Nodes (23): filtrar_fomag_sin_contrato(), construir_matriz(), construir_matriz_transito(), construir_reservas(), enriquecer_matriz(), exportar(), hoja_consumos(), hoja_lotes() (+15 more)

### Community 1 - "ProyeccionProcessor"
Cohesion: 0.07
Nodes (5): main(), _valorizar_estado(), ProyeccionProcessor, cubrir(), suma_mol()

### Community 2 - "leer_csv_pipe"
Cohesion: 0.14
Nodes (15): csv_mantis(), test_archivo_sano_no_repara_nada(), test_columna_de_texto_que_no_existe(), test_cuenta_las_filas_reparadas(), test_fila_corta_queda_vacia_al_final(), test_la_columna_de_texto_conserva_el_pipe(), test_la_cuenta_sobrevive_al_recorte_de_columnas(), test_las_columnas_despues_del_texto_quedan_en_su_sitio() (+7 more)

### Community 3 - "requerimientos.txt"
Cohesion: 0.06
Nodes (43): fastapi, jinja2, openpyxl 3.1.5, pandas 3.0.3, PyMySQL, python-multipart, SQLAlchemy, streamlit 1.60.0 (+35 more)

### Community 4 - "pandas"
Cohesion: 0.11
Nodes (19): test_avisa_los_meses_sin_datos(), test_consulta_mes_por_mes(), test_desde_despues_de_hasta_da_error(), test_solo_se_guardan_los_meses_de_hace_2_meses_o_mas(), dias_guarda_desde_proyeccion(), info_producto_desde_maestro(), lotes_repartibles_desde_archivo(), molecula_por_codigo() (+11 more)

### Community 5 - "proyeccion/exportar.py"
Cohesion: 0.22
Nodes (7): limpiar_df(), _cols_pendientes(), construir_hojas(), _descripcion_columna(), exportar_excel(), colorear_encabezados(), _escribir()

### Community 6 - "CLAUDE.md"
Cohesion: 0.31
Nodes (3): graphify skill (.claude/skills/graphify/SKILL.md), /graphify trigger, graphify-out knowledge graph

### Community 7 - "calidad/rutas.py"
Cohesion: 0.10
Nodes (24): armar_equipos(), armar_lectura(), contar(), estado_equipos(), estado_general(), evaluar(), jornada_actual(), _o_na() (+16 more)

### Community 8 - "mejor_opcion/motor.py"
Cohesion: 0.15
Nodes (11): calcular_mejor_opcion(), candidatos(), _cod(), _empates(), exportar(), _fila(), generar_mejor_opcion(), lp_desde_archivo() (+3 more)

### Community 10 - "conftest.py"
Cohesion: 0.14
Nodes (7): abastecimiento(), correr_abastecimiento(), correr_mejor_opcion(), hojas_del_excel(), mc(), mejor_opcion(), proyeccion()

### Community 11 - "test_mejor_opcion.py"
Cohesion: 0.07
Nodes (20): comparar_con_foto(), _bodegas(), test_global_tiene_todas_las_bodegas_de_config(), test_igual_a_la_foto(), test_no_hay_cantidades_negativas(), test_pesos_suman_100(), test_repartido_igual_en_todas_las_hojas(), test_sin_contrato_fomag_da_error() (+12 more)

### Community 12 - "test_validacion.py"
Cohesion: 0.15
Nodes (8): _problemas(), _problemas_pantalla(), _rotar(), test_pantalla_todas_las_casillas_avisan(), test_proyeccion_todas_las_casillas_avisan(), test_proyeccion_valorizados_cambiados(), test_reparto_transito_en_recibidos(), test_reparto_valorizados_cambiados()

### Community 13 - "cargar_datos"
Cohesion: 0.18
Nodes (7): leer_con_encabezado(), codigos_fomag_desde_archivo(), _cum_y_expediente(), medicamentos_comerciales(), mejor_opcion_generar(), cargar_datos(), _excel_o_tabla()

### Community 14 - "test_consumos.py"
Cohesion: 0.24
Nodes (9): _abrir(), _faltan(), subir(), test_carga_igual_con_la_tabla_de_la_base_que_con_el_archivo(), test_pantalla_avisa_los_meses_que_no_estan_en_la_base(), test_pantalla_sin_meses_ni_archivos_da_error(), test_reparto_avisa_los_meses_que_no_estan_en_la_base(), test_reparto_pide_al_menos_3_meses() (+1 more)

### Community 15 - "test_proyeccion.py"
Cohesion: 0.21
Nodes (8): correr_proyeccion(), hojas_proyeccion(), test_consumo_3_meses_cuadra_con_la_fuente(), test_homologado_igual_a_cubierto_por_molecula(), test_igual_a_la_foto(), test_no_presta_mas_de_su_sobrante(), test_sin_contrato_fomag_da_error(), test_total_es_dispensacion_mas_remisiones()

### Community 16 - "Revision"
Cohesion: 0.18
Nodes (3): test_el_aviso_llega_a_la_casilla(), _explicar(), Revision

### Community 17 - "abastecimiento/rutas.py"
Cohesion: 0.27
Nodes (3): abastecimiento_consumo(), abastecimiento_pagina(), reparto_pagina()

### Community 18 - "proyeccion/rutas.py"
Cohesion: 0.20
Nodes (12): respuesta_excel(), respuesta_excel_df(), consumos(), _consumos(), dashboard(), descargar(), generar(), proyeccion() (+4 more)

### Community 19 - "db.py"
Cohesion: 0.48
Nodes (5): consultar_abastecimiento(), consultar_dispensacion(), consultar_remisiones(), get_engine(), periodos_cargados()

### Community 20 - "menu.py"
Cohesion: 0.60
Nodes (3): compras_pagina(), home(), inventarios_pagina()

## Ambiguous Edges - Review These
- `resultado.html` → `GET /dashboard/{id}`  [AMBIGUOUS]
  templates/proyeccion.html · relation: references

## Knowledge Gaps
- **10 isolated node(s):** `pandas 3.0.3`, `streamlit 1.60.0`, `GET /abastecimiento/consumo`, `seccion template variable`, `GET /rotacion/{tipo}` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 143 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProyeccionProcessor` connect `ProyeccionProcessor` to `abastecimiento/motor.py`, `proyeccion/exportar.py`, `mejor_opcion/motor.py`, `conftest.py`, `cargar_datos`, `test_proyeccion.py`, `proyeccion/rutas.py`?**
  _High betweenness centrality (0.150) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `ProyeccionProcessor` (e.g. with `rotacion_por_punto()` and `calcular_mejor_opcion()`) actually correct?**
  _`ProyeccionProcessor` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `pandas 3.0.3`, `streamlit 1.60.0`, `GET /abastecimiento/consumo` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `abastecimiento/motor.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10569105691056911 - nodes in this community are weakly interconnected._
- **Why does `leer_csv_pipe()` connect `leer_csv_pipe` to `pandas`, `test_mejor_opcion.py`, `cargar_datos`, `Revision`, `abastecimiento/rutas.py`, `proyeccion/rutas.py`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `leer_csv_pipe()` (e.g. with `test_el_aviso_llega_a_la_casilla()` and `abastecimiento_reparto()`) actually correct?**
  _`leer_csv_pipe()` has 4 INFERRED edges - model-reasoned connections that need verification._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `resultado.html` and `GET /dashboard/{id}`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._