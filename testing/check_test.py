import unittest
import sys
from pathlib import Path

# Agregar el directorio padre para importar app.py
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import RecetasApp


class TestFinalRecetas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = RecetasApp()

    def assertCostoTotal(self, plato, esperado):
        res = self.app.calcular_costo_receta(plato, '2026-03-15')
        self.assertTrue('costo_ars' in res, f"Error calculando {plato}: {res}")
        self.assertAlmostEqual(res['costo_ars'], esperado, places=2)

    def test_01_asado_con_ensalada_criolla(self):
        self.assertCostoTotal('Asado con ensalada criolla', 7925.0)

    def test_02_pollo_al_horno_con_papas_y_zanahorias(self):
        self.assertCostoTotal('Pollo al horno con papas y zanahorias', 6975.0)

    def test_03_ensalada_de_atun_merluza_con_espinaca(self):
        self.assertCostoTotal('Ensalada de atún (merluza) con espinaca', 9350.0)

    def test_04_lomo_salteado_con_brocoli_y_morron(self):
        self.assertCostoTotal('Lomo salteado con brócoli y morrón', 16325.0)

    def test_05_cerdo_con_batatas_al_horno(self):
        self.assertCostoTotal('Cerdo con batatas al horno', 12800.0)

    def test_06_berenjenas_rellenas_con_carne_picada(self):
        self.assertCostoTotal('Berenjenas rellenas con carne picada', 10800.0)

    def test_07_supremas_de_pollo_con_pure_de_zapallo_y_brocoli(self):
        self.assertCostoTotal('Supremas de pollo con puré de zapallo y brócoli', 10225.0)

    def test_08_entrana_con_ensalada_tibia_de_remolacha(self):
        self.assertCostoTotal('Entraña con ensalada tibia de remolacha', 15437.50)

    def test_09_pejerrey_al_horno_con_verduras_de_estacion(self):
        self.assertCostoTotal('Pejerrey al horno con verduras de estación', 14525.0)

    def test_10_salteado_de_carne_con_choclo_y_acelga(self):
        self.assertCostoTotal('Salteado de carne con choclo y acelga', 16687.50)

if __name__ == '__main__':
    unittest.main()
