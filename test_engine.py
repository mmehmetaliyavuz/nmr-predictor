import csv
import unittest
from rdkit import Chem
from engine import run_prediction, table_rows, spectrum, diagram, export_csv, model

class EngineTests(unittest.TestCase):
    def test_verified_model(self):
        self.assertEqual(model().ENCODER, "moleditpy-rdkit-stereo-fragment-v4")
    def test_ethyl_acetate_protons(self):
        m,r=run_prediction("CCOC(C)=O","SMILES","1H","CDCl3",True)
        self.assertEqual(len(r["data"]),8)
        self.assertEqual(r["unsupported"],[])
        rows=table_rows(r)
        self.assertEqual([x[2] for x in rows],[4.17,2.06,1.285])
        self.assertEqual([x[8] for x in rows],[2,3,3])
        self.assertEqual([x[1] for x in rows],["2","5","1"])
        self.assertIn("<svg",diagram(m,[1]))
        self.assertEqual(len(spectrum(rows,"1H","CDCl3").data),3)
    def test_ethyl_acetate_carbons(self):
        _,r=run_prediction("CCOC(C)=O","SMILES","13C","CDCl3",False)
        self.assertEqual([x[2] for x in table_rows(r)],[170.7,60.4,20.9,14.4])
    def test_ethanol_excludes_oh(self):
        _,r=run_prediction("CCO","SMILES","1H","CDCl3",True)
        self.assertEqual(len(r["data"]),5)
        self.assertEqual(len(r["unsupported"]),1)
        path=export_csv(r,"CCO")
        with open(path,encoding="utf-8-sig") as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),6)
        self.assertEqual(rows[-1]["status"],"unsupported")
        self.assertEqual(rows[-1]["ppm"],"")
        self.assertIn("nmrshiftdb2",rows[0]["attribution"])
    def test_benzene(self):
        _,r=run_prediction("c1ccccc1","SMILES","1H","CDCl3",True)
        self.assertEqual({x["ppm"] for x in r["data"]},{7.36})
        self.assertEqual(len(spectrum(table_rows(r),"1H","CDCl3").data),1)
    def test_no_guess_when_data_missing(self):
        _,r=run_prediction("CCO","SMILES","13C","CDCl3",True)
        self.assertEqual(r["data"],[])
        self.assertEqual(len(r["unsupported"]),2)
    def test_reject_boron(self):
        with self.assertRaisesRegex(ValueError,"elements outside"):
            run_prediction("FB(F)F","SMILES","13C","CDCl3",True)
    def test_reject_invalid(self):
        with self.assertRaises(ValueError): run_prediction("???","SMILES","1H","CDCl3",True)
    def test_molfile(self):
        m=Chem.MolFromSmiles("CCOC(C)=O")
        _,r=run_prediction(Chem.MolToMolBlock(m),"Çizim","1H","CDCl3",True)
        self.assertEqual([x[2] for x in table_rows(r)],[4.17,2.06,1.285])
    def test_pooled_labels(self):
        _,r=run_prediction("CCOC(C)=O","SMILES","1H","THF-d8",True)
        self.assertTrue(r["data"])
        self.assertTrue(all(x["method"]=="pooled_environment" for x in r["data"]))
    def test_no_solvent_fallback(self):
        _,r=run_prediction("CCOC(C)=O","SMILES","1H","THF-d8",False)
        self.assertFalse(r["data"])
if __name__=="__main__": unittest.main()
