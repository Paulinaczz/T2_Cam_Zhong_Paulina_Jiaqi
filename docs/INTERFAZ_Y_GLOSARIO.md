# Interfaz y diccionario de PDS-QA

Cambios locales de presentación sobre v1.0.1-tesis. No se ha creado commit, push, tag ni release.

## Pantallas

- Menú: se conservan identidad, colores y navegación UI01–UI06. Se retiran distintivos académicos y de modelo, sin retirar controles internos de integridad.
- UI01: objetivo, SVM, E6, 21 métricas, flujo y advertencia. Botón Comenzar análisis a ancho completo, sin descarga ni contexto académico.
- UI02: mantiene carga, validación y ambas descargas. Diccionario de métricas cerrado por defecto, tabla de tres columnas con texto ajustado y selector de métrica.
- UI04: Ranking del modelo como primera pestaña y Comparar estrategias como segunda. La matriz y ambas exportaciones originales se conservan. Glosario de ocho indicadores y advertencias de interpretación.
- UI06: Información técnica y limitaciones cerrada por defecto. Se mantiene la separación entre antecedentes, resultados OE3 y calibrador operativo.

## Diccionario

Los nombres se contrastaron con el esquema cargado por el modelo. El diccionario es contenido de ayuda y no interviene en validación ni inferencia. Los términos McCabe/Halstead no garantizan equivalencia entre extractores externos. La definición de l se presenta como nivel teórico de Halstead, diferenciada de n y LOC.

| Métrica | Significado | Interpretación |
|---|---|---|
| loc | Líneas de código según el conteo McCabe. | Describe el tamaño usado por los rankings basados en LOC. |
| v(g) | Complejidad ciclomática: caminos independientes del flujo. | Resume las alternativas de ejecución que conviene revisar. |
| ev(g) | Complejidad esencial: estructura que queda al simplificar bloques estructurados. | Describe cuánto se aparta el flujo de una estructura sencilla. |
| iv(g) | Complejidad de diseño: decisiones relacionadas con llamadas a otros módulos. | Describe la complejidad de las conexiones del módulo. |
| n | Longitud de Halstead: total de operadores y operandos. | Resume la cantidad de elementos del código; no cuenta líneas. |
| v | Volumen de Halstead: medida calculada con la longitud y el vocabulario. | Describe el volumen simbólico del código. |
| l | Nivel de Halstead: indicador teórico inverso a la dificultad. | Describe el nivel de abstracción estimado; no es longitud ni LOC. |
| d | Dificultad de Halstead: indicador calculado con operadores y operandos. | Resume dificultad teórica; no mide dificultad percibida por personas. |
| i | Contenido de información de Halstead. | Relaciona el volumen con el nivel teórico del programa. |
| e | Esfuerzo teórico de Halstead. | Es una estimación matemática, no horas reales de trabajo de QA. |
| b | Estimación teórica de defectos de Halstead. | No cuenta errores encontrados ni equivale a la predicción de PDS-QA. |
| t | Tiempo teórico de Halstead. | No mide tiempo real de desarrollo, revisión ni ejecución. |
| lOCode | Líneas de código según el conteo Halstead. | Es un conteo distinto de loc; no deben intercambiarse. |
| lOComment | Líneas de comentarios. | Describe documentación en el código, sin garantizar su calidad. |
| lOBlank | Líneas en blanco. | Describe separación visual; no demuestra calidad ni defectos. |
| locCodeAndComment | Líneas que combinan código y comentarios. | Describe la presencia conjunta de código y comentarios. |
| uniq_Op | Operadores distintos, como operaciones y símbolos del lenguaje. | Describe la variedad de operaciones utilizadas. |
| uniq_Opnd | Operandos distintos, como variables y constantes. | Describe la variedad de elementos sobre los que se opera. |
| total_Op | Número total de apariciones de operadores. | Cuenta operaciones, incluidas las repeticiones. |
| total_Opnd | Número total de apariciones de operandos. | Cuenta usos de variables y constantes, incluidas las repeticiones. |
| branchCount | Cantidad de ramas del flujo de control. | Describe alternativas del flujo; no es un conteo de defectos. |

## Validación ejecutada

- 23 pruebas aprobadas, cero fallidas y cero omitidas (6,88 s). Solo las dos pruebas de presentación fueron adaptadas con autorización.
- CSV de 18 módulos y 21 métricas: clases, scores, tres rankings y bytes de ambas exportaciones idénticos antes/después.
- SQLite aislada: UUID, hashes, estado COMPLETADA y 18 predicciones comprobados; conexiones cerradas y directorio temporal eliminado.
- E6, calibrador, módulos src/pds y 30 hashes de salidas científicas verificados sin cambios.
- Las pruebas existentes cubren el rechazo de entradas inválidas. La revisión visual real se hizo en Inicio y Carga; la navegación, predicción y las otras vistas indicadas se probaron mediante AppTest.
- git diff --check correcto.

El comando sin rutas intentó recorrer dependencias antiguas de results_tmp y produjo 19 errores de colección. Para ejecutar la suite del producto sin recorrer esos directorios locales:

    python -m pytest -q tests

[Registro de comprobaciones](../evidencias/interfaz_producto/VALIDACION.json)

## Revisión local

Abrir http://localhost:8501 y actualizar el navegador. En UI02 abrir Diccionario de métricas; cargar ejemplo_carga.csv y validar. Ejecutar predicción, revisar ambas pestañas de UI04 y consultar UI05. La información científica resumida queda en UI06.

Para iniciar desde la raíz con el entorno instalado:

    python -m streamlit run app.py
