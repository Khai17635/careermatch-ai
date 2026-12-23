from streamlit.testing.v1 import AppTest


def test_pages() -> None:
    app = AppTest.from_file("../app.py", default_timeout=45).run()
    assert not app.exception and app.metric[0].value == "8"
    for i in range(1, 8):
        app.button(key=f"nav{i}").click().run()
        assert not app.exception and not app.error
    app.selectbox(key="ui_language").select("Tiếng Việt").run()
    app.button(key="nav1").click().run()
    assert app.title[0].value == "Đối sánh công việc"
    assert not app.exception and not app.error


def test_private_session() -> None:
    app = AppTest.from_file("../app.py", default_timeout=45).run()
    app.text_area[0].input("Skills: Java")
    next(b for b in app.button if b.label == "Use this resume").click().run()
    assert app.metric[0].value == "1"
    app.button(key="nav1").click().run()
    assert not app.exception and not app.get("plotly_chart")
    app.text_input[0].input("Backend")
    app.text_area[-1].input("Required: Java and SQL")
    next(b for b in app.button if b.label == "Add role").click().run()
    assert not app.exception and app.get("plotly_chart")
    next(b for b in app.button if b.label == "Clear session").click().run()
    assert not app.exception and not app.session_state["cv"] and not app.session_state["extra"]


def test_opt_in_history(tmp_path, monkeypatch) -> None:
    database = tmp_path / "summaries.sqlite3"
    monkeypatch.setenv("CAREERMATCH_DB", str(database))
    app = AppTest.from_file("../app.py", default_timeout=45).run()
    app.button(key="nav7").click().run()
    assert not database.exists()
    app.toggle[0].set_value(True).run()
    app.button(key="nav1").click().run()
    next(b for b in app.button if b.label == "Save summary locally").click().run()
    assert database.exists() and app.success
    app.button(key="nav7").click().run()
    assert len(app.dataframe[0].value) == 1
    next(b for b in app.button if b.label == "Delete selected summary").click().run()
    assert not app.exception and not app.dataframe
