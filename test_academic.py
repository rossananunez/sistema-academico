import unittest
from academic import evaluar

class EvaluacionTest(unittest.TestCase):
    def check(self, a, b, asistencia, rec, result, approved):
        datos = dict(alumno="Prueba", parcial_1=str(a), parcial_2=str(b),
                     porcentaje_asistencia=str(asistencia), nota_supletorio=str(rec))
        evaluado = evaluar(datos)
        self.assertEqual(evaluado[6:], (result, approved))
        self.assertAlmostEqual(evaluado[4], (a+b)/2)

    def test_casos(self):
        self.check(10,10,69.99,0,"Reprueba por faltas",0)
        self.check(6,8,70,0,"Aprueba",1)
        self.check(5,5,70,7,"Aprueba en recuperación",1)
        self.check(6.99,6.99,100,6.99,"Reprueba en recuperación",0)
        self.check(4.99,4.99,100,10,"Reprueba por notas",0)

    def test_validacion(self):
        base=dict(alumno="Prueba", parcial_1="6", parcial_2="6", porcentaje_asistencia="70", nota_supletorio="7")
        for cambio in (dict(alumno=" "), dict(parcial_1="11"), dict(parcial_2="NaN"),
                       dict(porcentaje_asistencia="-1"), dict(nota_supletorio="")):
            with self.subTest(cambio=cambio), self.assertRaises(ValueError):
                evaluar(base | cambio)

if __name__ == "__main__":
    unittest.main()
