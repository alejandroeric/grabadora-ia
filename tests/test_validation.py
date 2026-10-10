"""Tests de validación de datos de entrada."""
import pytest

from validation import (
    ValidationError,
    validate_chat_input,
    validate_informe,
    validate_marcas_input,
    validate_session_input,
)


def test_valid_session_input_trims_strings():
    clean = validate_session_input({"title": "  Clase  ", "transcript": "  hola  "})
    assert clean["title"] == "Clase"
    assert clean["transcript"] == "hola"
    assert clean["messages"] == []


def test_session_requires_title():
    with pytest.raises(ValidationError):
        validate_session_input({"title": "  ", "transcript": "hola"})


def test_session_requires_transcript():
    with pytest.raises(ValidationError):
        validate_session_input({"title": "Clase", "transcript": "   "})


def test_session_rejects_invalid_message_role():
    with pytest.raises(ValidationError):
        validate_session_input(
            {"title": "C", "transcript": "t", "messages": [{"role": "bot", "content": "x"}]}
        )


def test_session_body_must_be_dict():
    with pytest.raises(ValidationError):
        validate_session_input("no soy un dict")


# ---------- Informe y marcas de resaltado ----------
def test_session_without_informe_is_none():
    clean = validate_session_input({"title": "C", "transcript": "t"})
    assert clean["informe"] is None


def test_session_with_valid_informe():
    clean = validate_session_input(
        {
            "title": "C",
            "transcript": "t",
            "informe": {
                "tipo": "clase",
                "contenido": "Hola mundo",
                "marcas": [{"start": 0, "end": 4, "tipo": "amarillo"}],
            },
        }
    )
    assert clean["informe"]["tipo"] == "clase"
    assert clean["informe"]["marcas"][0]["tipo"] == "amarillo"


def test_informe_requires_contenido():
    with pytest.raises(ValidationError):
        validate_informe({"tipo": "clase", "contenido": "   "})


def test_informe_rejects_invalid_tipo():
    with pytest.raises(ValidationError):
        validate_informe({"tipo": "fiesta", "contenido": "algo"})


def test_marca_rejects_invalid_color():
    with pytest.raises(ValidationError):
        validate_marcas_input({"marcas": [{"start": 0, "end": 2, "tipo": "celeste"}]})


def test_marca_accepts_fluor_and_negrita():
    clean = validate_marcas_input(
        {
            "marcas": [
                {"start": 0, "end": 2, "tipo": "rosa_fluor"},
                {"start": 3, "end": 5, "tipo": "negrita"},
            ]
        }
    )
    assert len(clean) == 2


def test_marca_rejects_inverted_range():
    with pytest.raises(ValidationError):
        validate_marcas_input({"marcas": [{"start": 5, "end": 2, "tipo": "verde"}]})


def test_marca_rejects_out_of_bounds():
    with pytest.raises(ValidationError):
        validate_marcas_input({"marcas": [{"start": 0, "end": 50, "tipo": "verde"}]}, 10)


def test_valid_chat_input():
    clean = validate_chat_input({"transcript": "hola", "question": "  ¿qué dijo?  "})
    assert clean["question"] == "¿qué dijo?"
    assert clean["transcript"] == "hola"


def test_chat_requires_question():
    with pytest.raises(ValidationError):
        validate_chat_input({"transcript": "hola", "question": ""})


def test_chat_requires_transcript():
    with pytest.raises(ValidationError):
        validate_chat_input({"transcript": "", "question": "¿algo?"})
