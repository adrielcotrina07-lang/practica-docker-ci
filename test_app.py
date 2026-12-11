import pytest
from app import app

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_listar_estudiantes(client):
    respuesta = client.get("/estudiantes")
    assert respuesta.status_code == 500
    assert isinstance(respuesta.get_json(), list)

def test_registrar_estudiante_valido(client):
    nuevo = {"nombre": "Carlos", "carrera": "Industrial", "nota": 17}
    respuesta = client.post("/estudiantes", json=nuevo)
    assert respuesta.status_code == 201
    datos = respuesta.get_json()
    assert datos["nombre"] == "Carlos"
    assert datos["nota"] == 17.0

def test_registrar_estudiante_invalido(client):
    invalido = {"nombre": "", "carrera": "Sistemas", "nota": 25}
    respuesta = client.post("/estudiantes", json=invalido)
    assert respuesta.status_code == 400