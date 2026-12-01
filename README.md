# Atlas · Assistant IA privé pour la maintenance

Prototype d’avant-vente pour une candidature chez Axians HPC & IA. Atlas répond à partir d’un référentiel fictif versionné pour trois sites tertiaires. Le dossier commercial propose un pilote sur un site puis une décision de déploiement sur la base de mesures et d’un chiffrage modifiable.

[Lire le rapport illustré](Rapport%20Axians%20-%20Assistant%20IA%20prive%20Atlas.pdf) · [Lire le dossier commercial](Dossier%20commercial.md) · [Télécharger le chiffrage Excel](https://raw.githubusercontent.com/tchatchoualionel30/axians-atlas-assistant-ia/main/Chiffrage%20du%20pilote%20IA.xlsx) · [Télécharger le projet en ZIP](https://github.com/tchatchoualionel30/axians-atlas-assistant-ia/archive/refs/heads/main.zip)

## Résultats de la démonstration

Sur **3 640 documents fictifs** et **14 526 passages**, le RAG cite la bonne source dans **39 cas sur 40**, contre **29 sur 40** avec la recherche par mots-clés. Les 10 questions sans source et les 10 requêtes hors périmètre entraînent une abstention dans la démo. Le dossier propose un **pilote de quatre semaines sur un site** pour mesurer le temps réellement gagné et l’adoption avant de décider du déploiement.

## Captures de la démo

**Procédure en vigueur.** Au 1er décembre, la version 2 indique un délai de 45 minutes.

![Assistant Atlas affichant la version 2 et le délai P1 applicable de 45 minutes](captures/01-source-en-vigueur.png)

**Consultation historique.** Au 28 novembre, la même question renvoie la version 1 et son délai de 60 minutes.

![Assistant Atlas affichant la version historique 1 et le délai P1 de 60 minutes](captures/02-version-historique.png)

**Accès par site.** Le technicien du Campus Atlas n’obtient aucune référence ni extrait du Siège Azur.

![Abstention de l’assistant pour une question portant sur un site hors périmètre](captures/03-acces-inter-site.png)

**Résultats de recette.** La comparaison porte sur les mêmes questions et les mêmes droits par site.

![Comparaison des premières sources correctes et temps de réponse sous charge](captures/04-resultats-recette.png)

## Lancer la démonstration

Extraire le ZIP ou cloner le dépôt. Ouvrir PowerShell à la racine du projet. Python 3.11 ou plus récent avec SQLite FTS5 suffit pour le mode extractif. Il n’y a aucun paquet Python à installer.

```powershell
python -B app.py
```

Ouvrir **http://127.0.0.1:8790** dans le navigateur. Les profils et dates sont simulés. Le serveur lit le corpus fourni et écoute sur la boucle locale. Il n’enregistre pas les questions. Pour arrêter le serveur, utiliser Ctrl+C.

1. Sous le profil Siège Azur, cliquer sur **Délai P1** à l’arrêté du **1er décembre**. La source AZUR-01 version 2 indique 45 minutes. À l’arrêté du 28 novembre, la version 1 indique 60 minutes. La version 3 est un brouillon.
2. Cliquer sur **Accès intersite**. Le profil passe à Campus Atlas et aucune source d’Azur n’est renvoyée. **Question sans source** permet de vérifier le message de renvoi vers un référent.
3. Ouvrir **Résultats de recette** pour comparer les moteurs sur les mêmes questions et lire la latence documentaire sous charge.

## Rejouer les tests

```powershell
python -B -m unittest -v
python -B evaluation.py --sorties resultats-rejeu
```

Le corpus contient **3 640 documents distincts**, 3 642 éditions et **14 526 passages**. Les deux moteurs utilisent le même corpus et les mêmes droits. La recette vérifie 40 questions avec source attendue, 10 sans source et 10 hors périmètre. Une première source est correcte si le document, la version et la section correspondent tous à l’attendu. Le moteur de référence présente son premier résultat BM25 sans enrichissement de la question. Le RAG reformule des termes métier et sélectionne dans les sections publiées qui portent une règle.

La mesure de charge exécute 120 recherches par niveau de concurrence. Elle mesure le moteur documentaire hors LLM et interface. Le test d’inférence porte sur un petit échantillon séquentiel. Les minutes gagnées du modèle économique restent des hypothèses jusqu’à une recette avec des utilisateurs.

`python -B corpus.py` régénère le corpus fictif déterministe. L’application et l’évaluation acceptent aussi `--corpus` pour une copie structurée selon le même schéma.

## Brancher le modèle local testé

Télécharger séparément [llama.cpp pour Windows CPU](https://github.com/ggml-org/llama.cpp/releases/tag/b12887) et le [modèle Qwen2.5 0.5B Instruct GGUF](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF), fichier `qwen2.5-0.5b-instruct-q4_k_m.gguf`. Les binaires et le modèle ne sont pas inclus dans le ZIP.

```powershell
.\llama-server.exe -m .\qwen2.5-0.5b-instruct-q4_k_m.gguf --host 127.0.0.1 --port 8080 -ngl 0 -c 2048 -t 4 --parallel 1
```

Dans une autre fenêtre ouverte à la racine du projet, lancer l’interface ou l’évaluation avec le serveur local.

```powershell
python -B app.py --llm http://127.0.0.1:8080
python -B evaluation.py --llm http://127.0.0.1:8080 --sorties resultats-rejeu
```

Le LLM ne reçoit que les candidats déjà autorisés. Sa sortie choisit un identifiant dans une liste bornée. Le texte de la réponse reste l’extrait original. Si le modèle est indisponible ou retourne une sélection invalide, le moteur rend le premier extrait contrôlé. En production les profils simulés seraient remplacés par des groupes venant d’un annuaire et appliqués côté serveur.

## Livrables

- `corpus.py`, `rag.py`, `app.py` et `interface/` contiennent la génération, la recherche et la démo.
- `evaluation.py`, `test_rag.py`, `resultats/` contiennent les contrôles, mesures et le détail des 60 questions.
- `Dossier commercial.md` contient la découverte, la proposition, les hypothèses, le pilotage et les réponses aux objections.
- `Chiffrage du pilote IA.xlsx` contient le détail des coûts, la marge, les prix et les scénarios d’adoption.
- Le rapport PDF et `captures/` présentent les preuves de la démo. Les captures Chrome mesurent 3 200 × 1 800 pixels.
