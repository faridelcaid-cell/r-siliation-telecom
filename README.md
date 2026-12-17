# 📡 ResiliScope : prédiction du risque de résiliation d'un abonné télécom

Application web (Streamlit, interface sombre et interactive) qui estime la **probabilité qu'un abonné résilie son abonnement**,
à partir d'un modèle de classification (forêt aléatoire) entraîné avec Python et scikit-learn.

> ⚠️ Le résultat est une **estimation statistique**, pas une certitude. Voir la page « Limites » de l'application.

## Objectifs
- Nettoyer un jeu de données brut d'abonnés (formats mélangés, doublons, valeurs impossibles).
- Entraîner et évaluer un modèle de classification (`resilie` : 1 = résilie, 0 = reste).
- Fournir une application web en français : tableau de bord, formulaire de prédiction avec profils d'exemple, jauge de risque, facteurs d'influence, explication du modèle et limites.

## Technologies
Python 3.12 · pandas · NumPy · scikit-learn (Random Forest) · matplotlib (notebook) · Streamlit · Altair · joblib

## Contenu du dépôt
| Fichier | Rôle |
|---|---|
| `tpr.ipynb` | Notebook : diagnostic, nettoyage, graphiques, entraînement, évaluation, sauvegarde du modèle |
| `modele.py` | Charge le modèle, valide et prépare les données saisies, calcule la prédiction |
| `app.py` | Application Streamlit (5 pages : accueil, tableau de bord, prédiction, modèle, limites) |
| `.streamlit/config.toml` | Thème sombre de l'application |
| `modele_resiliation.joblib` | Modèle entraîné + statistiques agrégées pour le tableau de bord |
| `requirements.txt` | Bibliothèques nécessaires (versions exactes) |

## Données et confidentialité
Le fichier brut `abonnes_brut_graine7.csv` **n'est pas publié** (`.gitignore`). L'application n'en a pas besoin :
le fichier `.joblib` contient le modèle et uniquement des **statistiques agrégées** (taux par groupe, métriques),
aucune ligne de client.

## Installation (Windows, terminal VS Code)
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
Pour exécuter le notebook, installer aussi : `pip install matplotlib ipykernel`.

## Régénérer le modèle (si besoin)
1. Placer `abonnes_brut_graine7.csv` à côté de `tpr.ipynb`.
2. Ouvrir `tpr.ipynb` et lancer toutes les cellules (**Run All**).
3. La dernière cellule recrée `modele_resiliation.joblib` et `requirements.txt`.
Ces deux fichiers vont ensemble : le modèle doit être rechargé avec la **même version de scikit-learn** que celle qui l'a créé.

## Lancer l'application
```powershell
streamlit run app.py
```
Puis ouvrir http://localhost:8501.

## Déploiement (Streamlit Community Cloud)
1. Envoyer le projet sur GitHub (dépôt public, ou privé avec accès accordé à Streamlit).
2. Sur https://share.streamlit.io : *Create app* → choisir le dépôt, la branche `main` et le fichier principal `app.py`.
3. Dans *Advanced settings*, choisir la version de Python **3.12**.
4. Cliquer sur *Deploy* : on obtient un lien public.

## Performances (jeu de test, 20 % des clients)
Accuracy ≈ 89 % · AUC ≈ 0,85 · précision (résiliation) ≈ 82 % · rappel (résiliation) ≈ 35 %.
Le modèle détecte surtout les clients qui restent ; il repère environ un tiers des résiliations,
car elles sont minoritaires (≈ 14,5 %).

## Limites
- Estimation probabiliste, à utiliser comme aide à la décision uniquement.
- Peu de résiliations dans les données, donc détection incomplète.
- Corrélation n'est pas causalité ; performances susceptibles de baisser si le contexte change.
- Projet d'apprentissage, pas un outil prêt pour la production.
