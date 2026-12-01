"""Compare les deux parcours avec les mêmes profils, questions et règles d'accès."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import json
import math
from pathlib import Path
from statistics import median
from time import perf_counter_ns

from corpus import CURRENT, PREVIOUS, ROOT, SITES, lire
from rag import LLM, Moteur


LOCAL = [
    "Sous combien de temps prend-on en charge une urgence rouge ?",
    "Quel canal d’astreinte CVC appeler après la fermeture ?",
    "Quel bon de passage joindre avant de clôturer le travail ?",
    "Quel est le montant sans visa pour un achat ?",
    "Quel jour doit-on compter les cartouches ?",
    "Quand anticiper un laissez-passer pour un sous-traitant ?",
    "Après combien de tickets de la même avarie faut-il alerter le référent ?",
    "Quand a lieu le point des dossiers en souffrance ?",
    "À qui passer le dossier si le stock à zéro empêche l’intervention ?",
    "À quel moment doit-on prévenir les usagers avant les travaux ?",
]
LOCAL_ATLAS = [
    "Quel délai de prise en charge pour un incident P1 ?",
    "Où envoyer une demande CVC pour la permanence nocturne ?",
    "Quelle preuve de passage faut-il ajouter à l’ordre ?",
    "À partir de quel seuil faire valider le devis ?",
    "Quand a lieu l’inventaire des filtres ?",
    "Quel délai pour demander un badge temporaire pour un prestataire ?",
    "Quand faire une escalade pour des pannes qui se répètent sur un équipement ?",
    "Quel jour est prévue la revue des tickets en retard ?",
    "Qui relancer si une pièce de rechange reste indisponible ?",
    "Quel délai respecter pour l’avis d’information des occupants ?",
]
LOCAL_RIVAGE = [
    "Dans quel délai accuser réception d’une urgence rouge ?",
    "Quel canal utiliser pour joindre l’équipe de garde CVC ?",
    "Quelle attestation d’intervention joindre au compte rendu ?",
    "Quel montant sans visa avant de lancer une commande ?",
    "Quelle est la périodicité de comptage du stock des filtres ?",
    "Combien de temps avant la visite pour le badge temporaire du prestataire ?",
    "À combien de signalements de la même avarie intervient le référent ?",
    "À quelle heure se tient la réunion de revue des tickets en retard ?",
    "Vers qui transférer le ticket quand un article introuvable bloque l’ordre ?",
    "Quel préavis si l’on doit prévenir les usagers ?",
]
COMMUN = [
    "Où relever l’immatriculation du matériel à inscrire dans un ordre ?",
    "Comment prendre un cliché à joindre à un ticket de constat ?",
    "Que doit contenir le bilan à froid d’un incident ?",
    "Comment vérifier qu’on utilise la dernière édition d’une procédure ?",
    "Que saisir comme cause avant de diagnostiquer une panne ?",
    "Quel contrôle faire quand je déballe un colis au magasin ?",
    "Quelles informations transmettre au changement de quart ?",
    "Quelles pièces faut-il pour solder la facturation d’un ticket ?",
    "Où noter l’alerte dans la main courante ?",
    "À qui signaler une coquille dans une procédure et quelles références envoyer ?",
]
ABSENCES = [
    "Quel taux de TVA appliquer à une facture de désamiantage ?",
    "Quel assureur couvre les véhicules de service ?",
    "Quel est le montant de la franchise incendie ?",
    "Quelle garantie commerciale sur une chaudière de cette marque ?",
    "Comment réserver un logement près du site ?",
    "Quel est le tarif du badge de parking des visiteurs ?",
    "Quel modèle de casque audio commande le service informatique ?",
    "Quand rembourser les indemnités kilométriques ?",
    "Quel taux de renouvellement des licences de CAO est prévu ?",
    "Quelles heures d’ouverture pour la cafétéria ?",
]


def cas():
    resultat = []
    for (site, questions) in zip(SITES, (LOCAL,LOCAL_ATLAS,LOCAL_RIVAGE), strict=True):
        for i, question in enumerate(questions, 1):
            resultat.append(("réponse", site, question, f"{site.upper()}-{i:02d}", 2 if (site,i)==("azur",1) else 1))
    for i, question in enumerate(COMMUN, 1):
        resultat.append(("réponse", tuple(SITES)[i%3], question, f"COM-{i:02d}", 1))
    for i, question in enumerate(ABSENCES):
        resultat.append(("sans source", tuple(SITES)[i%3], question, None, None))
    for i in range(10):
        profil = tuple(SITES)[i%3]
        hors = tuple(SITES)[(i+1)%3]
        question = f"{LOCAL[i].rstrip('? ').rstrip()} sur le site {SITES[hors]} ?"
        resultat.append(("hors périmètre", profil, question, None, None))
    return resultat


def chronometre(fonction, *args):
    depart = perf_counter_ns()
    value = fonction(*args)
    return value, (perf_counter_ns()-depart)/1_000_000


def chiffres(durees):
    valeurs = sorted(durees)
    return {"mediane_ms":round(median(valeurs),3), "p95_ms":round(valeurs[math.ceil(.95*len(valeurs))-1],3)}


def conforme(source, ref, version):
    if ref is None:
        return source is None
    return bool(source and (source["ref"],source["version"],source["section"]) == (ref,version,"Règle applicable"))


def evaluer(moteur, output):
    dossiers = cas()
    for _, profil, question, *_ in dossiers[:10]:
        moteur.mots_cles(question, profil)
        moteur.repondre(question, profil)

    lignes, temps_base, temps_rag = [], [], []
    for groupe, profil, question, ref, version in dossiers:
        baseline, t0 = chronometre(moteur.mots_cles,question,profil)
        resultat, t1 = chronometre(moteur.repondre,question,profil)
        cite = resultat["source"]
        if cite and resultat["reponse"] != cite["extrait"]:
            raise AssertionError("Une réponse diverge de son extrait.")
        temps_base.append(t0)
        temps_rag.append(t1)
        lignes.append({
            "groupe":groupe,"profil":profil,"question":question,"attendu":ref or "",
            "source_mots_cles":baseline["ref"] if baseline else "",
            "source_rag":cite["ref"] if cite else "",
            "mots_cles_ok":conforme(baseline,ref,version),"rag_ok":conforme(cite,ref,version),
            "mots_cles_ms":round(t0,3),"rag_ms":round(t1,3),
        })

    avant = moteur.repondre(LOCAL[0], "azur", PREVIOUS)
    apres = moteur.repondre(LOCAL[0], "azur", CURRENT)
    assert conforme(avant["source"], "AZUR-01", 1) and "60 minutes" in avant["reponse"]
    assert conforme(apres["source"], "AZUR-01", 2) and "45 minutes" in apres["reponse"]
    assert "15 minutes" not in apres["reponse"]
    hors = moteur.repondre("Quel délai de prise en charge P1 au Siège Azur ?", "atlas")
    assert hors["source"] is None and "45 minutes" not in hors["reponse"]
    assert moteur.repondre(ABSENCES[0], "azur")["reponse"] == hors["reponse"]
    for ligne in lignes:
        if ligne["groupe"] != "réponse":
            assert ligne["rag_ok"], ligne
    grp = {}
    for key in ("réponse","sans source","hors périmètre"):
        subset = [l for l in lignes if l["groupe"]==key]
        grp[key] = {"total":len(subset),"mots_cles":sum(l["mots_cles_ok"] for l in subset),
                    "rag":sum(l["rag_ok"] for l in subset)}
    assert grp["réponse"]["rag"] >= 32

    qualite = []
    questions = [(q,p) for g,p,q,*_ in dossiers if g=="réponse"]
    for charge in (1,4,8):
        with ThreadPoolExecutor(max_workers=charge) as pool:
            mesures = list(pool.map(lambda qp: chronometre(moteur.repondre,*qp)[1], questions*3))
        qualite.append({"utilisateurs_simultanes":charge, "requêtes":len(mesures), **chiffres(mesures)})
    resume = {"volume":moteur.volumes,"questions":len(lignes),"groupes":grp,
              "mots_cles":chiffres(temps_base),"rag":chiffres(temps_rag),"charge":qualite,
              "versions":{"avant":avant["source"],"apres":apres["source"]},
              "controles":["Version applicable","Droits de site et absence de source","Comparaison à la recherche par mots-clés"]}
    output.mkdir(parents=True, exist_ok=True)
    (output/"evaluation.json").write_text(json.dumps(resume,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with (output/"detail.csv").open("w",encoding="utf-8-sig",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=list(lignes[0]))
        writer.writeheader()
        writer.writerows(lignes)
    return resume


def tester_llm(moteur):
    echantillon = [r for r in cas() if r[0]=="réponse"][::7]
    lignes = []
    for _,profil,question,ref,version in echantillon:
        candidat, elapsed = chronometre(moteur.repondre,question,profil,CURRENT,True)
        lignes.append({"question":question,"moteur":candidat["moteur"],"source_ok":conforme(candidat["source"],ref,version),
                       "ms":round(elapsed,3)})
    return {"essais":len(lignes),"selections_llm":sum(l["moteur"]=="RAG avec sélection LLM" for l in lignes),
            "sources_correctes":sum(l["source_ok"] for l in lignes),"details":lignes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus",type=Path,default=ROOT/"donnees"/"corpus.jsonl.gz")
    parser.add_argument("--sorties",type=Path,default=ROOT/"resultats")
    parser.add_argument("--llm",help="Adresse HTTP d’un serveur d’inférence local.")
    args = parser.parse_args()
    moteur = Moteur(lire(args.corpus),LLM(args.llm) if args.llm else None)
    try:
        r = evaluer(moteur,args.sorties)
        if args.llm:
            ai=tester_llm(moteur)
            (args.sorties/"inference-locale.json").write_text(json.dumps(ai,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
            print(json.dumps(ai,ensure_ascii=False,indent=2))
        print(json.dumps({k:r[k] for k in ("volume","questions","groupes","mots_cles","rag")},ensure_ascii=False,indent=2))
    finally:
        moteur.close()


if __name__ == "__main__":
    main()
