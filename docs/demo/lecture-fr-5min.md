# DevMind · Démonstration complète

**05:00 · Transcription de la démonstration**

Narration française synthétisée localement avec Qwen3-TTS à partir de la voix d’un membre de l’équipe. Les temps d’inférence sont raccourcis au montage.

## 00:00 – 00:13 · Connexion

Bonjour, je me connecte à DevMind. Aujourd’hui, on va vérifier une promesse faite au client. La livraison est-elle vraiment gratuite dès cinquante euros ?

## 00:13 – 00:20 · Nouveau projet

Depuis le tableau de bord, je crée un projet et je parcours mon ordinateur.

## 00:20 – 00:24 · Explorateur

L’explorateur de fichiers s’ouvre.

## 00:24 – 00:28 · Sélection

Je sélectionne le dossier Livraison Express.

## 00:28 – 00:32 · Autorisation

Je confirme l’envoi des quatre fichiers.

## 00:32 – 00:40 · Import local

Je vérifie ma sélection. DevMind travaille sur une copie. Mes fichiers d’origine restent intacts.

## 00:40 – 00:49 · Dix tâches

Je peux choisir parmi dix tâches. Chacune a son propre adaptateur et ses paramètres, ici à droite.

## 00:49 – 00:57 · Configuration

Pour préparer un plan de tests, je choisis le fichier de calcul des tarifs et Pytest.

## 00:57 – 01:02 · Exécution seule

Je lance cette tâche seule. On accélère l’attente.

## 01:02 – 01:12 · Scénarios

Le modèle propose trois scénarios. Pour un panier vide, il prévoit la gratuité. Première erreur, il faut compter cinq euros.

## 01:12 – 01:21 · Historique

Je reviens au projet. L’historique conserve les paramètres et les résultats. Je peux les consulter sans relancer le modèle.

## 01:21 – 01:31 · Workflow facultatif

Cette fois, je lance les sept agents. Je choisis la version affinée de T2 et je garde la demande d’approbation.

## 01:31 – 01:42 · Code source

Regardez la dernière ligne. La gratuité s’applique uniquement au-dessus de cinquante euros. À cinquante exactement, le client paie encore cinq euros.

## 01:42 – 01:46 · Analyse

Le premier agent analyse les fichiers.

## 01:46 – 01:50 · Revue

Après la revue, le modèle génère les tests.

## 01:50 – 01:54 · Tests

Les tests tournent dans un conteneur isolé.

## 01:54 – 01:58 · Contrôle

Puis viennent le diagnostic et la documentation.

## 01:58 – 02:07 · Approbation

DevMind demande mon accord. Je peux refuser. Ici, j’autorise seulement la compilation d’une copie dans un conteneur temporaire.

## 02:07 – 02:13 · Aperçu

La compilation réussit, mais le contrôle qualité échoue. Rien n’est publié.

## 02:13 – 02:22 · Analyse détaillée

L’analyse retrouve le service web et les fonctions de calcul. Elle indique aussi que deux fonctions ne sont pas documentées.

## 02:22 – 02:31 · Revue de code

La revue affirme que la fonction de livraison manque de documentation. Pourtant, sa description figure bien dans le code.

## 02:31 – 02:41 · Génération

Un des deux tests échoue à cinquante euros. L’agent propose six tests de plus, mais il importe un module qui n’existe pas.

## 02:41 – 02:52 · Diagnostic

L’exécution s’arrête avant les nouveaux tests. L’agent de débogage repère l’erreur d’import, mais il propose encore le mauvais chemin.

## 02:52 – 03:02 · Reprise manuelle

Sur une copie, je corrige l’import et la gestion des montants négatifs. Je garde les mêmes valeurs attendues.

## 03:02 – 03:12 · Relance Docker

Je relance les huit tests dans Docker. Deux échouent à cinquante euros. Les deux obtiennent cinq euros au lieu de zéro.

## 03:12 – 03:21 · Correction

Je remplace « supérieur » par « supérieur ou égal ». Les huit tests passent sur la copie. L’original reste intact.

## 03:21 – 03:29 · Qualité

La plateforme conserve le verdict initial. Mon essai sur la copie ne déclenche aucune publication.

## 03:29 – 03:38 · Documentation

La documentation annonce la gratuité dès cinquante euros. Elle décrit bien la règle, mais elle ne signale pas le défaut.

## 03:38 – 03:46 · DevOps

L’agent DevOps classe les erreurs et recommande de bloquer la livraison tant que les tests échouent.

## 03:46 – 03:55 · Traçabilité

On retrouve ici le modèle utilisé, son adaptateur éventuel, le nombre de jetons et le temps de réponse.

## 03:55 – 04:03 · Export

Je télécharge le rapport. Son identifiant permet de retrouver l’exécution et la version exacte du projet.

## 04:03 – 04:11 · Supervision

La page de supervision compare les temps de réponse et suit la consommation de jetons.

## 04:11 – 04:20 · Intégration continue

Pour DevMind, GitHub Actions confirme que l’interface compile et que les deux cent vingt-neuf tests passent.

## 04:20 – 04:31 · Entraînement

Nous avons entraîné un adaptateur LoRA sur seize questions. Après quarante-huit mises à jour, le score d’évaluation reste inchangé.

## 04:31 – 04:41 · Adaptation T2

Sur quatre essais de génération de tests, le modèle de base n’en réussit aucun. Avec T2, il en réussit deux.

## 04:41 – 04:51 · Quantification

En quatre bits, le pic mémoire baisse de trente-sept pour cent. Le score passe de soixante et un à quarante-quatre pour cent.

## 04:51 – 05:00 · Bilan

Revenons à notre client. Sur la copie corrigée, la livraison est gratuite dès cinquante euros. Les huit tests passent.
