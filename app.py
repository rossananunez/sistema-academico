import os
import sqlite3
from contextlib import closing
from flask import Flask, render_template, request, redirect, url_for
from academic import evaluar

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

def conectar():
    # El modo local es explícito: no se oculta una falla de Turso con otra base.
    if os.getenv("ACADEMIC_LOCAL") == "1" and not os.getenv("RENDER"):
        return sqlite3.connect(os.getenv("ACADEMIC_LOCAL_DB", "academico-local.db"))
    url = os.getenv("TURSO_DATABASE_URL", "")
    token = os.getenv("TURSO_AUTH_TOKEN", "")
    if not url.startswith("libsql://") or not token:
        raise RuntimeError("Configura TURSO_DATABASE_URL y TURSO_AUTH_TOKEN.")
    import libsql
    return libsql.connect(database=url, auth_token=token)

def inicializar(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS estudiantes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alumno TEXT NOT NULL,
            parcial_1 REAL NOT NULL,
            parcial_2 REAL NOT NULL,
            porcentaje_asistencia REAL NOT NULL,
            nota_final REAL NOT NULL,
            nota_supletorio REAL,
            resultado TEXT NOT NULL,
            aprobado INTEGER NOT NULL CHECK (aprobado IN (0,1))
        )
    """)
    conn.commit()

def consultar():
    with closing(conectar()) as conn:
        inicializar(conn)
        return conn.execute("""SELECT id, alumno, parcial_1, parcial_2,
            porcentaje_asistencia, nota_final, nota_supletorio, resultado, aprobado
            FROM estudiantes ORDER BY id DESC""").fetchall()

@app.get("/health")
def health():
    try:
        with closing(conectar()) as conn:
            inicializar(conn)
            conn.execute("SELECT 1").fetchall()
        return {"status": "ok"}, 200
    except Exception:
        return {"status": "unavailable"}, 503

@app.route("/", methods=["GET", "POST"])
def index():
    datos = {}
    error = None
    status = 200
    if request.method == "POST":
        datos = request.form.to_dict()
        try:
            registro = evaluar(datos)
        except ValueError as exc:
            error, status = str(exc), 400
        else:
            try:
                with closing(conectar()) as conn:
                    inicializar(conn)
                    conn.execute("""INSERT INTO estudiantes
                        (alumno, parcial_1, parcial_2, porcentaje_asistencia, nota_final,
                         nota_supletorio, resultado, aprobado) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                        registro)
                    conn.commit()
                return redirect(url_for("index", guardado=1), code=303)
            except Exception:
                app.logger.error("No se pudo confirmar el registro en la base de datos.")
                error, status = "No se pudo confirmar el guardado. Revisa el listado antes de intentar otra vez.", 503
    try:
        estudiantes = consultar()
    except Exception:
        app.logger.error("No se pudo consultar la base de datos.")
        estudiantes = None
        error = error or "No se pudo conectar a la base de datos. Revisa la configuración."
        status = 503
    cant_total = len(estudiantes) if estudiantes is not None else None
    cant_aprobados = sum(e[8] for e in estudiantes) if estudiantes is not None else None
    cant_reprobados = cant_total - cant_aprobados if estudiantes is not None else None
    return render_template("index.html", estudiantes=estudiantes, cant_total=cant_total,
        cant_aprobados=cant_aprobados, cant_reprobados=cant_reprobados,
        datos=datos, error=error, guardado=request.args.get("guardado") == "1" and not error,
        local=os.getenv("ACADEMIC_LOCAL") == "1" and not os.getenv("RENDER")), status

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
