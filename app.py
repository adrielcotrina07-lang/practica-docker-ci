import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)
DB = "estudiantes_api.db"

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

with get_db() as conn:
    conn.execute("""
    CREATE TABLE IF NOT EXISTS estudiantes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        carrera TEXT NOT NULL,
        nota REAL NOT NULL
    )
    """)

def validar(data):
    if not data or not str(data.get("nombre", "")).strip() or not str(data.get("carrera", "")).strip():
        return "Nombre y carrera son obligatorios."
    try:
        nota = float(data.get("nota"))
        if not (0 <= nota <= 20):
            return "La nota debe estar entre 0 y 20."
    except (TypeError, ValueError):
        return "La nota debe ser numérica."
    return None

@app.get("/estudiantes")
def listar():
    with get_db() as conn:
        filas = conn.execute("SELECT * FROM estudiantes").fetchall()
        return jsonify([dict(f) for f in filas]), 200

@app.get("/estudiantes/<int:id>")
def consultar(id):
    with get_db() as conn:
        fila = conn.execute("SELECT * FROM estudiantes WHERE id = ?", (id,)).fetchone()
        if not fila:
            return jsonify({"error": "No encontrado"}), 404
        return jsonify(dict(fila)), 200

@app.post("/estudiantes")
def registrar():
    data = request.get_json(silent=True)
    err = validar(data)
    if err:
        return jsonify({"error": err}), 400
    with get_db() as conn:
        cur = conn.execute(
            "INSERT INTO estudiantes (nombre, carrera, nota) VALUES (?, ?, ?)",
            (data["nombre"].strip(), data["carrera"].strip(), float(data["nota"]))
        )
        conn.commit()
        return jsonify({
            "id": cur.lastrowid,
            "nombre": data["nombre"].strip(),
            "carrera": data["carrera"].strip(),
            "nota": float(data["nota"])
        }), 201

@app.put("/estudiantes/<int:id>")
def actualizar(id):
    data = request.get_json(silent=True)
    err = validar(data)
    if err:
        return jsonify({"error": err}), 400
    with get_db() as conn:
        if not conn.execute("SELECT id FROM estudiantes WHERE id = ?", (id,)).fetchone():
            return jsonify({"error": "No encontrado"}), 404
        conn.execute(
            "UPDATE estudiantes SET nombre = ?, carrera = ?, nota = ? WHERE id = ?",
            (data["nombre"].strip(), data["carrera"].strip(), float(data["nota"]), id)
        )
        conn.commit()
        return jsonify({
            "id": id,
            "nombre": data["nombre"].strip(),
            "carrera": data["carrera"].strip(),
            "nota": float(data["nota"])
        }), 200

@app.delete("/estudiantes/<int:id>")
def eliminar(id):
    with get_db() as conn:
        if not conn.execute("SELECT id FROM estudiantes WHERE id = ?", (id,)).fetchone():
            return jsonify({"error": "No encontrado"}), 404
        conn.execute("DELETE FROM estudiantes WHERE id = ?", (id,))
        conn.commit()
        return jsonify({"mensaje": f"Estudiante {id} eliminado"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=False)