import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from app import app

class AppTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.env = patch.dict(os.environ, {"ACADEMIC_LOCAL":"1",
            "ACADEMIC_LOCAL_DB":str(Path(self.tmp.name)/"test.db"), "RENDER":""})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.client = app.test_client()
        self.base = dict(alumno="Estudiante ficticio", parcial_1="6",
            parcial_2="6", porcentaje_asistencia="70", nota_supletorio="7")

    def test_persistence_and_counters(self):
        self.assertEqual(self.client.get("/health").status_code, 200)
        for changes in [{}, dict(alumno="Caso faltas", porcentaje_asistencia="69.99"),
                        dict(alumno="Caso directo", parcial_1="8", parcial_2="8")]:
            response = self.client.post("/", data=self.base | changes)
            self.assertEqual(response.status_code,303)
        # A fresh client should see the same persistent records.
        html = app.test_client().get("/").get_data(as_text=True)
        for name in ["Estudiante ficticio", "Caso faltas", "Caso directo",
                     "Aprueba en recuperación", "Reprueba por faltas"]:
            self.assertIn(name,html)
        self.assertIn("Total de estudiantes</span><strong>3</strong>",html)
        self.assertIn("Aprobados</span><strong>2</strong>",html)
        self.assertIn("Reprobados</span><strong>1</strong>",html)

    def test_invalid_and_escaped(self):
        r = self.client.post("/", data=self.base | dict(nota_supletorio=""))
        self.assertEqual(r.status_code,400)
        self.assertIn("Total de estudiantes</span><strong>0</strong>",r.get_data(as_text=True))
        r = self.client.post("/", data=self.base | dict(alumno="<script>alert(1)</script>"), follow_redirects=True)
        self.assertIn("&lt;script&gt;",r.get_data(as_text=True))
        self.assertNotIn("<script>alert(1)</script>",r.get_data(as_text=True))

    def test_bad_credentials_fail_cleanly(self):
        with patch.dict(os.environ, {"ACADEMIC_LOCAL":"0","TURSO_DATABASE_URL":"","TURSO_AUTH_TOKEN":""}):
            self.assertEqual(self.client.get("/health").status_code,503)
            self.assertEqual(self.client.get("/").status_code,503)

if __name__ == "__main__":
    unittest.main()
