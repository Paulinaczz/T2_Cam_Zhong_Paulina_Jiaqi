from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.pds.model import load_model
from src.pds.service import prepare_csv, run_strategy_comparison
from pandas.testing import assert_frame_equal


ROOT = Path(__file__).resolve().parents[1]


def test_ui04_comparison_and_user_guidance(tmp_path, monkeypatch):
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
    assert_user_guidance(app)
    assert app.session_state["resultado"][0]
    assert_frame_equal(app.session_state["comparacion"], expected_comparison, check_exact=True)


def test_ui01_upload_dictionary_and_user_guidance(tmp_path, monkeypatch):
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
    assert_user_guidance(app)


def assert_user_guidance(app):
    text = "\n".join(str(element.value) for element in app.markdown)
    text += "\n" + "\n".join(str(element.value) for element in app.info)
    labels = [element.label for element in app.expander]
    assert "Información importante" in [element.value for element in app.subheader]
    for paragraph in (
        "PDS-QA utiliza Machine Learning para estimar qué módulos podrían contener defectos.",
        "Las predicciones sirven como apoyo para organizar la revisión del software, pero no confirman errores ni garantizan que un criterio de priorización sea siempre mejor.",
        "Los resultados deben interpretarse como recomendaciones y verificarse mediante pruebas de software.",
    ):
        assert paragraph in text
    assert "Información técnica y limitaciones" not in labels
    assert "¿Cuál es el alcance de la evaluación científica?" not in labels
    for obsolete in ("Wilcoxon", "bootstrap", "F1", "AUC", "OE3", "E6 obtuvo", "E7", "29.09", "p=", "Observación O1", "Documentación de resultados y límites", "github.com"):
        assert obsolete not in text
    assert "¿Qué debo revisar si mi CSV es rechazado?" in labels
    assert "¿Necesito subir código Java o un repositorio GitHub?" in labels
    assert "¿Qué significa score_riesgo?" in labels
    assert "21 métricas numéricas compatibles" in text
    assert "no debe presentarse como probabilidad porcentual" in text
