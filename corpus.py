"""Génère le référentiel documentaire entièrement fictif du pilote."""

import gzip
import io
import json
from pathlib import Path
from random import Random


ROOT = Path(__file__).resolve().parent
CURRENT = "2026-12-01"
PREVIOUS = "2026-11-28"
SITES = {"azur": "Siège Azur", "atlas": "Campus Atlas", "rivage": "Immeuble Rivage"}
PROFILES = {
    "azur": ("commun", "azur"), "atlas": ("commun", "atlas"), "rivage": ("commun", "rivage"),
    "exploitation": ("commun", "azur", "atlas", "rivage"),
}
LABELS = {
    "azur": "Technicien · Siège Azur", "atlas": "Technicien · Campus Atlas",
    "rivage": "Technicien · Immeuble Rivage", "exploitation": "Responsable d’exploitation · multisite",
}

# Titres, mots métier, formulation de référence et règle publiée par site.
LOCAL = [
    ("Délai de prise en charge P1", "prise en charge priorité p1 urgence incident",
     "Une demande de priorité P1 doit être prise en charge sous {valeur}. Le délai commence à la création du ticket GMAO.",
     ("45 minutes", "30 minutes", "60 minutes")),
    ("Canal d’astreinte CVC", "canal astreinte cvc appel garde nuit",
     "Une demande CVC hors horaires passe par {valeur}. Indiquer le site et le numéro du ticket.",
     ("la file Azur Nuit", "la file Atlas Nuit", "la file Rivage Nuit")),
    ("Attestation d’intervention", "attestation compte rendu preuve joindre clôture",
     "Avant clôture, joindre {valeur} à l’ordre de travail et renseigner l’heure de rétablissement.",
     ("le formulaire AZ-CR2", "le formulaire AT-CR4", "le formulaire RI-CR1")),
    ("Validation du devis", "devis seuil autorisation validation dépense",
     "Un devis au-dessus de {valeur} doit être validé par le responsable de site avant commande.",
     ("1 200 euros", "900 euros", "1 500 euros")),
    ("Inventaire des filtres", "inventaire filtres stock comptage périodicité",
     "Le comptage des filtres CVC a lieu {valeur}. Les écarts sont saisis dans la GMAO par le magasinier.",
     ("le premier lundi du mois", "le dernier mardi du mois", "le deuxième jeudi du mois")),
    ("Badge de sous-traitance", "badge temporaire prestataire accueil accès",
     "Pour un badge temporaire de sous-traitance, déposer la demande {valeur} avant la visite.",
     ("24 heures ouvrées", "48 heures ouvrées", "72 heures ouvrées")),
    ("Escalade d’un incident récurrent", "escalade incident récurrence répétition panne",
     "Le référent méthodes examine un équipement après {valeur} tickets similaires sur la même installation.",
     ("trois", "quatre", "deux")),
    ("Revue des tickets en retard", "revue tickets retard réunion arriéré",
     "La revue des ordres en retard se tient {valeur}. Préparer pour chaque ordre un motif et une action.",
     ("le lundi à 9 h", "le mercredi à 14 h", "le jeudi à 10 h")),
    ("Pièce de rechange indisponible", "pièce rechange indisponible rupture approvisionnement relance",
     "Si la pièce de rechange est indisponible, affecter le ticket à {valeur} et noter le délai confirmé.",
     ("l’équipe Appro Azur", "l’équipe Appro Atlas", "l’équipe Appro Rivage")),
    ("Information des occupants", "information occupants avis communication indisponibilité",
     "L’avis aux occupants avant une intervention planifiée se publie {valeur} avant le début prévu.",
     ("deux jours ouvrés", "un jour ouvré", "trois jours ouvrés")),
]

COMMON = [
    ("Saisie de l’équipement", "équipement identification référence immatriculation registre",
     "À la création d’un ordre, relever l’identifiant GMAO sur l’étiquette de l’équipement et vérifier le local."),
    ("Photo de constat", "photo constat cliché image preuve",
     "La photo de constat cadre uniquement l’équipement concerné et se joint au ticket correspondant."),
    ("Retour d’expérience", "rex retour expérience revue enseignement",
     "Le retour d’expérience distingue les faits observés, les hypothèses et les actions restant à vérifier."),
    ("Vérification d’une version", "version document édition applicable obsolète",
     "Vérifier la date d’effet et le statut publié avant d’utiliser une procédure en intervention."),
    ("Codification d’une panne", "cause panne symptôme diagnostic qualification",
     "Saisir le symptôme observé. Renseigner une cause seulement après validation du diagnostic par le référent."),
    ("Réception d’une pièce", "réception pièce colis livraison magasin",
     "À réception, comparer la référence du colis au bon de commande et signaler un écart au magasinier."),
    ("Transmission de poste", "transmission poste relève passation équipe",
     "Lors de la relève, indiquer les ordres ouverts, leur état et la prochaine action avec son responsable."),
    ("Clôture administrative", "clôture administrative ticket facture réception",
     "La clôture administrative requiert un compte rendu validé et une référence de commande renseignée."),
    ("Consigne de supervision", "supervision consigne alerte enregistrement journal",
     "Inscrire l’alerte dans le journal de supervision et lier son enregistrement au ticket si un ordre est ouvert."),
    ("Demande de correction documentaire", "correction documentaire erratum révision demande",
     "Transmettre au référent documentaire le code, la version, le paragraphe concerné et la correction proposée."),
]

ASSETS = ("ventilateur", "pompe", "CTA", "convecteur", "compteur", "registre d’air",
          "groupe de ventilation", "circulateur", "sonde", "échangeur", "armoire", "variateur")
JOURNALS = ("Ronde", "Analyse d’intervention", "Fiche de suivi", "Compte rendu", "Maintenance périodique")
SECTIONS = (
    ("Périmètre", "Équipement {asset}, zone {zone}. Le relevé du {jour} couvre la vérification visuelle et l’actualisation de la fiche du matériel."),
    ("Constat", "Lors de la visite en zone {zone}, le technicien note {constat}. La photographie de référence reste jointe à l’ordre {ot}."),
    ("Historique", "Le référent compare les relevés du {jour} avec le dernier point de suivi. L’ordre {ot} est affecté à la famille {asset}."),
    ("Suites", "Le responsable doit vérifier {suite}, mettre à jour le ticket {ot} puis indiquer la date de la prochaine revue."),
)


def section(titre, texte, tags):
    return {"titre": titre, "texte": texte, "tags": tags}


def document(ref, titre, scope, version, effet, parties, statut="validé"):
    return {"ref": ref, "titre": titre, "scope": scope, "version": version,
            "effet": effet, "statut": statut, "sections": parties}


def regle(ref, titre, scope, version, effet, texte, tags, statut="validé"):
    return document(ref, titre, scope, version, effet, [
        section("Champ d’application", "Cette fiche s’applique aux activités de maintenance du périmètre indiqué.", "périmètre maintenance"),
        section("Règle applicable", texte, tags),
        section("Trace dans la GMAO", "Reporter la référence de la procédure dans l’ordre et consigner le périmètre de consultation.", "gmao référence trace"),
    ], statut)


def generer(chemin, volume=3600):
    documents = []
    for i, (scope, site) in enumerate(SITES.items()):
        for j, (titre, tags, texte, valeurs) in enumerate(LOCAL, 1):
            ref = f"{scope.upper()}-{j:02d}"
            documents.append(regle(ref, titre, scope, 1, "2026-08-03", texte.format(valeur=valeurs[i]), tags))
    for j, (titre, tags, texte) in enumerate(COMMON, 1):
        documents.append(regle(f"COM-{j:02d}", titre, "commun", 1, "2026-08-03", texte, tags))
    titre, tags, texte, _ = LOCAL[0]
    documents[0] = regle("AZUR-01", titre, "azur", 1, "2026-08-03", texte.format(valeur="60 minutes"), tags)
    documents += [
        regle("AZUR-01", titre, "azur", 2, "2026-11-30", texte.format(valeur="45 minutes"), tags),
        regle("AZUR-01", titre, "azur", 3, "2026-12-01", texte.format(valeur="15 minutes"), tags, "brouillon"),
    ]

    rng = Random(134055)
    scopes = tuple(SITES) + ("commun",)
    for i in range(1, volume+1):
        asset = rng.choice(ASSETS)
        scope = scopes[i % len(scopes)]
        zone = f"N{rng.randint(0, 7)}-{rng.randint(1, 24):02d}"
        values = {
            "asset": asset, "zone": zone, "jour": f"{rng.randint(1,28):02d}/{rng.randint(1,11):02d}/2026",
            "ot": f"MT-{40000+i:05d}",
            "constat": rng.choice(("un repère illisible", "un bruit à surveiller", "une mesure à confirmer",
                                  "un délai de mise à jour", "un écart d’inventaire", "une référence à clarifier")),
            "suite": rng.choice(("la disponibilité de l’accès", "la référence constructeur", "l’affectation du local",
                                 "la date de la dernière ronde", "la nature de l’écart", "le statut du devis")),
        }
        documents.append(document(f"EXP-{i:05d}", f"{rng.choice(JOURNALS)} · {asset} {zone}", scope, 1,
                          "2026-11-28", [section(t, body.format(**values), f"{asset} {t}") for t, body in SECTIONS]))

    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as zipped:
        with io.TextIOWrapper(zipped, encoding="utf-8", newline="\n") as out:
            for doc in documents:
                out.write(json.dumps(doc, ensure_ascii=False, separators=(",", ":"))+"\n")
    return {"documents": len({d["ref"] for d in documents}), "editions": len(documents),
            "passages": sum(len(d["sections"]) for d in documents), "volumetrie_fond": volume}


def lire(chemin):
    with gzip.open(chemin, "rt", encoding="utf-8") as file:
        return [json.loads(ligne) for ligne in file]


if __name__ == "__main__":
    print(generer(ROOT/"donnees"/"corpus.jsonl.gz"))
