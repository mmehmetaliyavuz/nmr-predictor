import unittest
import app
class AppTests(unittest.TestCase):
    def test_ui_callback(self):
        out=app.predict("SMILES","CCOC(C)=O","","1H","CDCl3",True)
        self.assertIn("8/8",out[3]); self.assertTrue(out[4]); self.assertEqual(len(out[2]),3)
        self.assertIn("<svg",out[0])
    def test_error_clears_results(self):
        out=app.predict("SMILES","invalid","","1H","CDCl3",True)
        self.assertIsNone(out[1]); self.assertEqual(out[2],[]); self.assertIsNone(out[4])
