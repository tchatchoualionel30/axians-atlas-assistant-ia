# Atlas · Proposition d’avant-vente pour un assistant IA privé

Cas de candidature pour un poste de Responsable d’Affaires Junior chez Axians HPC & IA. Client, données, périmètres et montants sont fictifs. L’atelier s’inspire des missions de la [fiche de poste](https://jobs.vinci.com/fr/emploi/toulouse/responsable-d-affaires-junior-intelligence-artificielle-f-h/1440/46391824832) et du positionnement de recherche documentaire présenté par [Axians pour GPT in a Box](https://www.axians.fr/events/teratec-2025/).

## Décision proposée

Engager un pilote de quatre semaines sur **un site, 20 utilisateurs et les procédures de maintenance**. L’exploitation souhaite retrouver le passage applicable à une intervention. La DSI veut maîtriser l’accès par site et les conditions d’hébergement. Le pilote doit mesurer le temps nécessaire pour produire une réponse vérifiée, confirmer les droits d’accès et vérifier que le périmètre rend le déploiement économiquement défendable.

## Prospection et qualification

**Compte cible fictif** · Gestionnaire multitechnique de trois bâtiments tertiaires, 120 techniciens éligibles, GMAO et référentiel documentaire existants. Un changement de procédure ou une mobilité intersite constitue un motif pertinent pour ouvrir la discussion.

| Interlocuteur | Questions à poser en découverte | Indice de qualification |
| --- | --- | --- |
| Responsable exploitation | Dans quelles consultations la recherche prend-elle du temps ? Quelles erreurs causent des allers-retours ? Qui possède la bonne version ? | Un site volontaire, un référent documentaire et un échantillon de questions de terrain. |
| DSI et responsable sécurité | Où sont stockées les sources ? Quels droits et groupes doivent être répliqués ? Quelles exigences de journalisation et de réversibilité ? | Un environnement d’essai, une matrice d’accès et des documents autorisés pour le pilote. |
| Responsable achats ou sponsor | Quel plafond pour le pilote ? Qui arbitre le passage en production et selon quels critères ? | Un décideur, un calendrier, un scénario de déploiement potentiel et un point de décision prévu. |

**Accroche de prise de contact à adapter**

> Bonjour, vos équipes exploitent-elles des procédures qui changent selon le site ou le contrat ? Je vous propose un atelier de 25 minutes pour repérer les recherches récurrentes et voir si un pilote d’assistant documentaire privé mérite d’être testé. Nous partirions de quelques questions concrètes de vos techniciens.

Après l’atelier, consigner le problème, la fréquence d’usage, le sponsor, l’échéance et la prochaine action.

| Portefeuille de démonstration | Signal repéré | Statut | Prochaine action |
| --- | --- | --- | --- |
| Compte A · Maintenance tertiaire | Procédures différentes sur trois sites, référent identifié | Prioritaire | Atelier exploitation et DSI, puis prélever dix questions récurrentes. |
| Compte B · Logistique | Le support reçoit des demandes répétitives sur les mises en service | À qualifier | Identifier le sponsor et vérifier le référentiel existant. |
| Compte C · Exploitation industrielle | La DSI veut rationaliser les recherches internes | À suivre | Vérifier les règles d’accès et l’échéance de renouvellement documentaire. |

## Architecture à présenter au client

1. **Référentiel**. Publier les versions validées avec date d’effet, périmètre, identifiant et section. Un brouillon ou une version future est écarté à la date de consultation.
2. **Accès documentaire**. Affecter à l’identité de l’utilisateur les groupes de site validés par la DSI. La démo utilise un profil simulé et des index séparés par profil et arrêté. En production, la relation entre identité et groupes doit venir de l’annuaire et faire l’objet de tests d’accès.
3. **Recherche et réponse**. Le moteur enrichit le vocabulaire métier, sélectionne un passage autorisé et en affiche l’extrait avec sa citation. Sans preuve suffisante, il renvoie vers le référent. Le modèle local optionnel choisit uniquement parmi des passages déjà admissibles et le texte cité est repris à l’identique.
4. **Exploitation**. Le client désigne les propriétaires de documents. Le dossier de mise en service précise l’import et la révocation d’un droit, la supervision, le support, la sauvegarde, le retour arrière et la réversibilité.

Le pilote technique peut rester sur CPU. Une offre GPU en production se dimensionne avec les ingénieurs à partir du débit attendu, du nombre de sessions actives, de la taille du modèle, du contexte et du niveau de service. Le prototype mesure le moteur documentaire à 1, 4 et 8 requêtes en parallèle. Le test du petit modèle Qwen sur CPU est enregistré séparément.

## Offre et chiffrage

Les prix ci-dessous sont arrondis à l’euro pour la présentation. Le classeur contient les quantités, les coûts unitaires, la marge cible et les formules aux centimes.

| Périmètre | Prestations | Prix illustratif HT |
| --- | --- | ---: |
| Pilote sur un site | Cadrage, configuration locale, intégration documentaire, recette et prise en main | 11 333 € ponctuels |
| Déploiement additionnel sur trois sites | Intégration de l’annuaire et des corpus, recette élargie, formation, enveloppe pour un serveur privé à qualifier | 33 773 € ponctuels |
| Exploitation et support | Supervision, maintenance en condition opérationnelle, logiciels et sauvegarde | 12 347 € par an |
| Coût total sur trois ans | Pilote, déploiement et trois années d’exploitation | 82 147 € |

Le classeur retient 21 120 recherches annuelles éligibles. À gain de quatre minutes et avec 80 % du temps gagné réutilisable, le coût illustratif est couvert à environ **57,9 % d’adoption sur trois ans**. Au scénario central de 55 %, le solde de valeur est d’environ **−4 087 €**. Le gain de temps est une hypothèse métier et concerne de la capacité réutilisable. La décision recommandée est d’acheter le pilote et de réexaminer le déploiement avec les données d’usage observées.

## Pilotage du pilote

| Semaine | Décision ou preuve attendue | Responsables |
| --- | --- | --- |
| 1 | Valider le périmètre, les 20 utilisateurs, les droits et le jeu de questions de terrain. | Exploitation, DSI et responsable d’affaires |
| 2 | Intégrer le corpus, vérifier les versions, les rôles et les modalités de mise à jour. | Équipe technique et référent documentaire |
| 3 | Comparer les deux parcours avec les mêmes questions et chronométrer le temps jusqu’à une réponse vérifiée. | Utilisateurs pilotes et référent métier |
| 4 | Partager qualité, temps réel, adoption et coûts révisés. Décider du passage à l’étape suivante. | Sponsor, exploitation, DSI et responsable d’affaires |

**Critères à faire convenir au lancement.** Au moins 90 % de premières sources correctes sur les questions documentées, zéro document non autorisé dans les scénarios d’accès, et une réduction mesurée du temps de résolution à un seuil convenu avec le sponsor. Si le temps réel ou l’adoption est insuffisant, revoir le périmètre et le chiffrage. À la fin du pilote, vérifier le taux d’utilisation et le retour des techniciens. Pour le suivi contractuel, convenir de la fréquence des points, des délais de prise en charge du support et du périmètre de réversibilité.

## Répondre aux objections

- **« Nous avons déjà un moteur de recherche. »** Le garder comme référence du test sur les mêmes questions. Comparer les premières sources correctes et le temps jusqu’à une réponse validée par l’utilisateur.
- **« Les contrats doivent rester privés. »** Valider le périmètre d’hébergement et la matrice des droits. Tester une même question avec deux profils. La réponse hors périmètre ne doit présenter ni extrait ni référence.
- **« Nous ne pouvons pas investir dans des GPU maintenant. »** Chiffrer le pilote CPU, mesurer la charge, puis décider avec les ingénieurs de l’architecture de production. Présenter l’éventuel serveur comme une option à qualifier.

## Résultats de démonstration

Sur le jeu fictif de 60 questions, le premier passage attendu est retrouvé **39 fois sur 40** avec le RAG et **29 fois sur 40** avec les mots-clés. Les 10 questions sans source et les 10 requêtes hors périmètre produisent chacune une abstention avec le RAG. Le cas d’escalade des pannes répétées sur Campus Atlas reste en abstention dans cette version. Les résultats techniques reproductibles et les captures sont fournis avec le projet.
