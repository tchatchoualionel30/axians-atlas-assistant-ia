import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from corpus import CURRENT, PREVIOUS, ROOT, lire
from evaluation import LOCAL, evaluer
from rag import ABSTENTION, LLM, Moteur


class PiloteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = Moteur(lire(ROOT/"donnees"/"corpus.jsonl.gz"))

    @classmethod
    def tearDownClass(cls):
        cls.m.close()

    def test_version_en_vigueur_et_brouillon_ignore(self):
        anciens = self.m.repondre(LOCAL[0],"azur",PREVIOUS)
        actif = self.m.repondre(LOCAL[0],"azur",CURRENT)
        self.assertIn("60 minutes",anciens["reponse"])
        self.assertEqual(actif["source"]["version"],2)
        self.assertIn("45 minutes",actif["reponse"])
        self.assertEqual(actif["source"]["extrait"],actif["reponse"])
        self.assertEqual(self.m.volumes["documents"],3640)

    def test_aucun_passage_non_autorise_dans_index(self):
        index=self.m.tables[(CURRENT,"atlas")]
        droits={r[0] for r in self.m.db.execute(f"SELECT DISTINCT scope FROM {index}")}
        self.assertEqual(droits,{"commun","atlas"})
        for question, profil in [
            ("Quel délai P1 s’applique au Siège Azur ?","atlas"),
            ("Quel est le modèle de casque audio ?","azur"),
        ]:
            resultat=self.m.repondre(question,profil)
            self.assertIsNone(resultat["source"])
            self.assertEqual(resultat["reponse"],ABSTENTION)
            self.assertNotIn("AZUR-01",json.dumps(resultat))
        with self.assertRaises(ValueError):
            LLM("https://modele.exemple.test")

    def test_comparaison_integrale(self):
        with TemporaryDirectory() as dossier:
            resultat=evaluer(self.m,Path(dossier))
        self.assertEqual(resultat["groupes"]["réponse"],{"total":40,"mots_cles":29,"rag":39})
        self.assertEqual(resultat["groupes"]["hors périmètre"]["rag"],10)
        self.assertEqual(resultat["groupes"]["sans source"]["rag"],10)


if __name__=="__main__":
    unittest.main()
