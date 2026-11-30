import csv
import re
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.pds.model import load_model
from src.pds.service import prepare_csv, run_strategy_comparison
from pandas.testing import assert_frame_equal


ROOT = Path(__file__).resolve().parents[1]


def test_ui04_favorable_projects_match_experimental_csv(tmp_path, monkeypatch):
    source = (
        ROOT
        / "research/experimentos/estrategia_esfuerzo/principal_deduplicada"
        / "diferencias_20pct_LOC_por_proyecto.csv"
    )
    with source.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    expected = {
        row["proyecto"]
        for row in rows
        if float(row["delta_ML_calibrado_por_LOC_menos_ManualUp"]) > 0
    }
    assert expected

    monkeypatch.setenv("PDS_DB_PATH", str(tmp_path / "ui04.sqlite3"))
    model = load_model(ROOT / "artifacts/models")
    sample = ROOT / "data/sample/ejemplo_carga.csv"
    app = AppTest.from_file(str(ROOT / "app.py"))
    app.session_state["entrada"] = prepare_csv(sample.read_bytes(), sample.name, model)
    app.session_state["pagina"] = "Validación"
    app.run()
    next(button for button in app.button if "Ejecutar predicción" in button.label).click().run()
    assert not app.exception
    assert not app.error

    assert [tab.label for tab in app.tabs] == ["Ranking del modelo", "Comparar estrategias"]
    operational_text = "\n".join(str(element.value) for element in app.markdown)
    assert "Observación O1" not in operational_text
    assert "Marco Metodológico" not in operational_text
    expected_comparison = run_strategy_comparison(app.session_state["entrada"], model)
    assert_frame_equal(app.session_state["comparacion"], expected_comparison, check_exact=True)
    assert "¿Qué significan estos indicadores?" in [element.label for element in app.expander]
    app.sidebar.radio[0].set_value("Ayuda").run()
    assert not app.exception and not app.error
    assert "Información técnica y limitaciones" in [element.label for element in app.expander]
    messages = "\n".join(str(element.value) for element in app.info)

    match = re.search(
        r"[Ll]a estrategia ML superó a ManualUp en \*\*(\d+) de los (\d+) proyectos\*\*\s*\(([^)]+)\)",
        messages,
    )
    assert match, messages
    displayed_projects = set(re.findall(r"[A-Z]+\d+", match.group(3)))
    assert (int(match.group(1)), int(match.group(2))) == (len(expected), len(rows))
    assert displayed_projects == expected


    assert "análisis exploratorio" in messages
    help_text = "\n".join(str(element.value) for element in app.markdown)
    assert "proyectos fuente de cada pliegue" in help_text
    assert "No valida el calibrador operativo único" in help_text
    assert "[-4.90" not in messages and "+4.84]" not in messages


def test_ui01_current_oe3_and_historical_e6_are_identified(tmp_path, monkeypatch):
    monkeypatch.setenv("PDS_DB_PATH", str(tmp_path / "inicio.sqlite3"))
    app = AppTest.from_file(str(ROOT / "app.py"))
    app.run()
    assert not app.exception
    assert not app.error
    assert not app.get("download_button")
    assert "Contexto del experimento científico y Observación O1" not in [item.label for item in app.expander]
    sidebar_text = str(app.sidebar)
    for removed in ("PROTOTIPO DE TESIS", "Modelo local verificado", "21 métricas estáticas compatibles", "Sin lectura automática"):
        assert removed not in sidebar_text
    next(button for button in app.button if "Comenzar análisis" in button.label).click().run()
    assert app.session_state["pagina"] == "Carga"
    assert [item.label for item in app.get("download_button")] == ["Descargar plantilla vacía", "Descargar CSV de ejemplo"]
    dictionary = next(item for item in app.expander if item.label == "Diccionario de métricas")
    assert not dictionary.proto.expanded
    expected_columns = load_model(ROOT / "artifacts/models").manifest["columnas"]
    assert app.table[0].value.index.tolist() == expected_columns
    next(item for item in app.selectbox if item.label == "Métrica a consultar").set_value("loc").run()
    assert app.table[0].value.index.tolist() == ["loc"]
    app.sidebar.radio[0].set_value("Ayuda").run()
    assert not app.exception and not app.error
    text = "\n".join(str(element.value) for element in app.markdown)

    assert "Evaluación histórica anterior de recetas fijas" in text
    assert "E6 permanece como modelo operativo previamente validado" in text
    assert "Resultados oficiales de OE3" in text
    path = ROOT / "evidencias/pi15/oe3/ejecucion_completa/resumen_algoritmos_externos.csv"
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    best_f1 = max(rows, key=lambda row: float(row["f1_macro_externo"]))
    best_ap = max(rows, key=lambda row: float(row["ap_macro_externo"]))
    best_auc = max(rows, key=lambda row: float(row["auc_macro_externo"]))
    assert best_f1["algoritmo"] == best_ap["algoritmo"] == "XGBoost"
    assert best_auc["algoritmo"] == "SVM"
    for row, key in ((best_f1, "f1_macro_externo"), (best_ap, "ap_macro_externo"),
                     (best_auc, "auc_macro_externo")):
        assert f'{float(row[key]):.6f}' in text
