"""Tests de la capa de datos: guardado y lectura de sesiones en SQLite."""
import db


def test_save_and_read_session(db_path):
    sid = db.save_session(db_path, "Clase de Historia", "El profe habló de la revolución.")
    assert isinstance(sid, int)

    session = db.get_session(db_path, sid)
    assert session["title"] == "Clase de Historia"
    assert "revolución" in session["transcript"]
    assert session["messages"] == []


def test_save_session_with_messages(db_path):
    msgs = [
        {"role": "user", "content": "¿Qué tareas dejó?"},
        {"role": "assistant", "content": "Leer el capítulo 3."},
    ]
    sid = db.save_session(db_path, "Clase", "Transcript de ejemplo", msgs)

    session = db.get_session(db_path, sid)
    assert len(session["messages"]) == 2
    assert session["messages"][0]["role"] == "user"
    assert session["messages"][1]["content"] == "Leer el capítulo 3."


def test_list_sessions(db_path):
    db.save_session(db_path, "A", "t1")
    db.save_session(db_path, "B", "t2")

    sessions = db.list_sessions(db_path)
    assert len(sessions) == 2
    assert {s["title"] for s in sessions} == {"A", "B"}
    # El listado no trae el transcript completo
    assert "transcript" not in sessions[0]


def test_delete_session_cascades_messages(db_path):
    sid = db.save_session(db_path, "X", "t", [{"role": "user", "content": "hola"}])
    assert db.delete_session(db_path, sid) is True
    assert db.get_session(db_path, sid) is None


def test_delete_missing_session_returns_false(db_path):
    assert db.delete_session(db_path, 999) is False


def test_get_missing_session_returns_none(db_path):
    assert db.get_session(db_path, 999) is None


# ---------- Informes con marcas de resaltado ----------
def test_save_session_with_informe(db_path):
    informe = {
        "tipo": "clase",
        "contenido": "TEMA PRINCIPAL: la revolución de mayo.",
        "marcas": '[{"start": 0, "end": 13, "tipo": "amarillo"}]',
    }
    sid = db.save_session(db_path, "Historia", "transcript", informe=informe)

    session = db.get_session(db_path, sid)
    assert len(session["informes"]) == 1
    guardado = session["informes"][0]
    assert guardado["tipo"] == "clase"
    assert "revolución" in guardado["contenido"]
    assert "amarillo" in guardado["marcas"]


def test_session_without_informe_has_empty_list(db_path):
    sid = db.save_session(db_path, "Clase", "transcript")
    assert db.get_session(db_path, sid)["informes"] == []


def test_update_informe_marcas(db_path):
    informe = {"tipo": "clase", "contenido": "texto largo del informe", "marcas": "[]"}
    sid = db.save_session(db_path, "Clase", "transcript", informe=informe)
    informe_id = db.get_session(db_path, sid)["informes"][0]["id"]

    nuevas = '[{"start": 0, "end": 5, "tipo": "verde_fluor"}]'
    assert db.update_informe_marcas(db_path, informe_id, nuevas) is True

    assert db.get_informe(db_path, informe_id)["marcas"] == nuevas


def test_update_marcas_missing_informe_returns_false(db_path):
    assert db.update_informe_marcas(db_path, 999, "[]") is False


def test_get_informe_missing_returns_none(db_path):
    assert db.get_informe(db_path, 999) is None


def test_delete_session_cascades_informes(db_path):
    informe = {"tipo": "clase", "contenido": "algo", "marcas": "[]"}
    sid = db.save_session(db_path, "X", "t", informe=informe)
    informe_id = db.get_session(db_path, sid)["informes"][0]["id"]

    db.delete_session(db_path, sid)
    assert db.get_informe(db_path, informe_id) is None


# ---------- Flujo HTTP completo (rutas) ----------
def _crear_sesion_con_informe(client):
    res = client.post(
        "/api/sessions",
        json={
            "title": "Clase de Historia",
            "transcript": "El profe habló de mayo.",
            "informe": {
                "tipo": "clase",
                "contenido": "TEMA PRINCIPAL: revolución de mayo.",
                "marcas": [{"start": 0, "end": 13, "tipo": "amarillo"}],
            },
        },
    )
    assert res.status_code == 201
    return res.get_json()["id"]


def test_route_save_and_read_session_with_informe(client):
    sid = _crear_sesion_con_informe(client)

    data = client.get(f"/api/sessions/{sid}").get_json()
    assert len(data["informes"]) == 1
    inf = data["informes"][0]
    assert "revolución" in inf["contenido"]
    # Las marcas vuelven como lista ya parseada, no como string JSON.
    assert inf["marcas"] == [{"start": 0, "end": 13, "tipo": "amarillo"}]


def test_route_update_marcas(client):
    sid = _crear_sesion_con_informe(client)
    informe_id = client.get(f"/api/sessions/{sid}").get_json()["informes"][0]["id"]

    res = client.put(
        f"/api/informes/{informe_id}/marcas",
        json={"marcas": [{"start": 0, "end": 4, "tipo": "verde_fluor"}]},
    )
    assert res.status_code == 200

    inf = client.get(f"/api/sessions/{sid}").get_json()["informes"][0]
    assert inf["marcas"] == [{"start": 0, "end": 4, "tipo": "verde_fluor"}]


def test_route_update_marcas_missing_informe(client):
    res = client.put("/api/informes/999/marcas", json={"marcas": []})
    assert res.status_code == 404


def test_route_rejects_marca_out_of_bounds(client):
    sid = _crear_sesion_con_informe(client)
    informe_id = client.get(f"/api/sessions/{sid}").get_json()["informes"][0]["id"]

    res = client.put(
        f"/api/informes/{informe_id}/marcas",
        json={"marcas": [{"start": 0, "end": 9999, "tipo": "amarillo"}]},
    )
    assert res.status_code == 400
