# Sistema académico

Aplicación educativa desarrollada con asistencia de IA a partir del algoritmo de evaluación suministrado para la actividad. Registra notas y asistencia mediante Flask y almacena los registros permanentemente en Turso.

**Aplicación publicada:** https://sistema-academico-h68q.onrender.com

## Reglas de evaluación

- Asistencia inferior al 70 %: reprobación por faltas.
- Promedio igual o superior a 7: aprobado.
- Promedio desde 5 hasta menos de 7: recuperación; se aprueba con una nota de recuperación igual o superior a 7.
- Promedio inferior a 5: reprobación por notas.

## Ejecución

Instala las dependencias con `pip install -r requirements.txt`.

Configura las variables de entorno `TURSO_DATABASE_URL` y `TURSO_AUTH_TOKEN` con tus propias credenciales. Nunca publiques el token.

Ejecuta `python app.py` y abre http://localhost:5000. Para probar sin Turso, configura `ACADEMIC_LOCAL=1` y ejecuta la aplicación; se usará SQLite local.

## Render

- Build Command: `pip install -r requirements.txt && python -m unittest discover -v`
- Start Command: `gunicorn app:app --bind 0.0.0.0:$PORT`
- Variables de entorno: `TURSO_DATABASE_URL` y `TURSO_AUTH_TOKEN`.

También se incluye `render.yaml` para configurar el servicio.

## Verificación

La aplicación desplegada fue probada con cuatro estudiantes ficticios y se comprobó la persistencia de los registros en Turso al volver a abrir la página. Para ejecutar las pruebas automatizadas: `python -m unittest discover -v`.

La aplicación es un ejercicio didáctico sin autenticación. No introducir expedientes reales de estudiantes.
