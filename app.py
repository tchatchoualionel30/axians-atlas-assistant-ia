"""Interface de démonstration exécutée sur la boucle locale."""

import argparse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import urlsplit

from corpus import CURRENT, LABELS, PREVIOUS, ROOT, lire
from rag import ARRETES, LLM, Moteur


STATIQUES = {"/":("index.html","text/html"), "/style.css":("style.css","text/css"),
             "/app.js":("app.js","text/javascript")}


def gestionnaire(moteur, resultats):
    class Handler(BaseHTTPRequestHandler):
        def envoyer(self, statut, data, mime):
            self.send_response(statut)
            self.send_header("Content-Type", mime+"; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self'; object-src 'none'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(data)

        def json(self, data, statut=HTTPStatus.OK):
            self.envoyer(statut,json.dumps(data,ensure_ascii=False).encode(), "application/json")

        def do_GET(self):
            chemin = urlsplit(self.path).path
            if chemin in STATIQUES:
                nom, mime = STATIQUES[chemin]
                self.envoyer(HTTPStatus.OK, (ROOT/"interface"/nom).read_bytes(),mime)
            elif chemin == "/api/etat":
                self.json({"volume":moteur.volumes,"profils":LABELS,"actuel":CURRENT,"precedent":PREVIOUS,
                           "llm":moteur.llm is not None})
            elif chemin == "/api/evaluation":
                rapport = resultats/"evaluation.json"
                if rapport.is_file():
                    self.envoyer(HTTPStatus.OK, rapport.read_bytes(),"application/json")
                else:
                    self.json({"erreur":"Lancez evaluation.py pour produire les résultats."},HTTPStatus.NOT_FOUND)
            else:
                self.json({"erreur":"Page introuvable."},HTTPStatus.NOT_FOUND)

        def do_POST(self):
            if urlsplit(self.path).path != "/api/recherche":
                self.json({"erreur":"Action inconnue."},HTTPStatus.NOT_FOUND)
                return
            attentes = (f"http://127.0.0.1:{self.server.server_port}",f"http://localhost:{self.server.server_port}")
            if self.headers.get("Origin") not in (*attentes,None):
                self.json({"erreur":"Origine inattendue."},HTTPStatus.FORBIDDEN)
                return
            try:
                taille = int(self.headers.get("Content-Length","0"))
                if not 1 <= taille <= 8192 or self.headers.get_content_type() != "application/json":
                    raise ValueError("Un petit objet JSON est attendu.")
                payload = json.loads(self.rfile.read(taille))
                if not isinstance(payload,dict):
                    raise ValueError("Un objet JSON est attendu.")
                question = payload.get("question")
                profil, arrete = payload.get("profil"), payload.get("arrete")
                if not isinstance(question,str) or not 1 <= len(question.strip()) <= 500:
                    raise ValueError("Renseignez une question de 1 à 500 caractères.")
                if not isinstance(profil,str) or profil not in LABELS or arrete not in ARRETES:
                    raise ValueError("Profil ou date de consultation invalide.")
                self.json(moteur.repondre(question,profil,arrete,payload.get("llm") is True))
            except (ValueError,TypeError):
                self.json({"erreur":"Vérifiez la question, le profil et l’arrêté."},HTTPStatus.BAD_REQUEST)

        def log_message(self, format, *args):
            # La démonstration ne conserve pas les questions et ne journalise pas les requêtes.
            return

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port",type=int,default=8790)
    parser.add_argument("--llm",help="Adresse HTTP d’un serveur d’inférence local.")
    parser.add_argument("--corpus",type=Path,default=ROOT/"donnees"/"corpus.jsonl.gz")
    parser.add_argument("--resultats",type=Path,default=ROOT/"resultats")
    args = parser.parse_args()
    moteur = Moteur(lire(args.corpus),LLM(args.llm) if args.llm else None)
    try:
        with ThreadingHTTPServer(("127.0.0.1",args.port),gestionnaire(moteur,args.resultats)) as server:
            print(f"http://127.0.0.1:{server.server_port}",flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        moteur.close()


if __name__ == "__main__":
    main()
