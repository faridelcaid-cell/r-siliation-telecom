"""Chargement du modèle de résiliation et préparation des données saisies.

Ce fichier est utilisé par l'application web (app.py). Il ne dépend d'aucun
chemin local : le modèle est cherché à côté de ce fichier.
"""
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

CHEMIN_MODELE = Path(__file__).parent / "modele_resiliation.joblib"

# Limites de validation des valeurs saisies : (minimum, maximum, libellé)
LIMITES = {
    "age": (15, 100, "L'âge"),
    "appels_min": (0, 5000, "Le nombre de minutes d'appel"),
    "data_mo": (0, 200000, "La consommation Internet (Mo)"),
    "sms": (0, 2000, "Le nombre de SMS"),
    "depense_fcfa": (0, 500000, "La dépense (FCFA)"),
    "nb_recharges": (0, 200, "Le nombre de recharges"),
    "reclamations_3m": (0, 10, "Le nombre de réclamations"),
    "note_reseau": (1, 5, "La note du réseau"),
    "variation_conso_pct": (-100, 500, "La variation de consommation (%)"),
    "anciennete_mois": (0, 600, "L'ancienneté (mois)"),
}

CHAMPS_ATTENDUS = list(LIMITES) + ["mobile_money", "departement", "zone", "type_offre"]


class ErreurModele(Exception):
    """Erreur lisible par l'utilisateur (modèle introuvable, saisie invalide...)."""


@lru_cache(maxsize=1)
def charger_artefact():
    """Charge le fichier .joblib (modèle + listes de valeurs + statistiques)."""
    if not CHEMIN_MODELE.exists():
        raise ErreurModele(
            "Le fichier « modele_resiliation.joblib » est introuvable. "
            "Lance d'abord la dernière cellule du notebook tpr.ipynb pour le créer, "
            "et place-le dans le même dossier que app.py."
        )
    try:
        artefact = joblib.load(CHEMIN_MODELE)
    except Exception as erreur:  # version de scikit-learn différente, fichier corrompu...
        raise ErreurModele(
            "Impossible de charger le modèle. Il a probablement été créé avec une autre "
            "version de scikit-learn : régénère le fichier avec le notebook et vérifie "
            f"requirements.txt. (Détail : {erreur})"
        ) from erreur
    for cle in ("modele", "colonnes", "departements", "zones", "offres", "valeurs_typiques", "stats"):
        if cle not in artefact:
            raise ErreurModele(f"Le fichier du modèle est incomplet (clé « {cle} » absente). Régénère-le avec le notebook.")
    return artefact


def preparer_entree(saisie: dict) -> pd.DataFrame:
    """Transforme une saisie (dictionnaire) en tableau d'une ligne,
    avec exactement les mêmes colonnes que pendant l'entraînement."""
    artefact = charger_artefact()

    manquants = [c for c in CHAMPS_ATTENDUS if c not in saisie or saisie[c] is None]
    if manquants:
        raise ErreurModele(f"Information(s) manquante(s) : {', '.join(manquants)}.")

    ligne = {}
    for champ, (minimum, maximum, libelle) in LIMITES.items():
        try:
            valeur = float(saisie[champ])
        except (TypeError, ValueError):
            raise ErreurModele(f"{libelle} doit être un nombre.") from None
        if not minimum <= valeur <= maximum:
            raise ErreurModele(f"{libelle} : la valeur saisie ({valeur:g}) doit être entre {minimum} et {maximum}.")
        ligne[champ] = valeur

    mobile = str(saisie["mobile_money"]).strip().lower()
    if mobile not in {"oui", "non", "1", "0"}:
        raise ErreurModele("Mobile Money doit être « oui » ou « non ».")
    ligne["mobile_money"] = 1.0 if mobile in {"oui", "1"} else 0.0

    # Variables catégorielles : même encodage 0/1 que get_dummies dans le notebook
    for champ, prefixe, valides in (
        ("departement", "departement", artefact["departements"]),
        ("zone", "zone", artefact["zones"]),
        ("type_offre", "type_offre", artefact["offres"]),
    ):
        valeur = str(saisie[champ]).strip().lower()
        if valeur not in valides:
            raise ErreurModele(f"Valeur inconnue pour « {champ} » : {saisie[champ]}.")
        for v in valides:
            ligne[f"{prefixe}_{v}"] = 1.0 if v == valeur else 0.0

    tableau = pd.DataFrame([ligne])
    inconnues = set(tableau.columns) - set(artefact["colonnes"])
    if inconnues:
        raise ErreurModele(f"Colonnes inattendues : {sorted(inconnues)}. Le modèle et l'application ne sont plus alignés.")
    # Même ordre de colonnes qu'à l'entraînement ; une colonne absente vaut 0
    return tableau.reindex(columns=artefact["colonnes"], fill_value=0.0)


def predire(saisie: dict) -> dict:
    """Retourne la classe prédite (0/1) et la probabilité estimée de résiliation (0 à 1)."""
    modele = charger_artefact()["modele"]
    donnees = preparer_entree(saisie)
    probabilite = float(modele.predict_proba(donnees)[0, 1])
    return {"classe": int(modele.predict(donnees)[0]), "probabilite": probabilite}


def facteurs_influents(saisie: dict, nombre: int = 3) -> dict:
    """Explique une prédiction : pour chaque information numérique, on la remplace par une valeur
    « typique » (médiane des clients) et on regarde de combien la probabilité change.
    - « augmentent » : informations qui font monter le risque pour ce client ;
    - « reduisent » : informations qui le font baisser.
    Les écarts sont en points de pourcentage."""
    artefact = charger_artefact()
    modele = artefact["modele"]
    typiques = artefact["valeurs_typiques"]
    base = float(modele.predict_proba(preparer_entree(saisie))[0, 1])

    champs, variantes = [], []
    for champ in list(LIMITES) + ["mobile_money"]:
        variante = dict(saisie)
        if champ == "mobile_money":
            typique = "oui" if typiques.get(champ, 0) >= 0.5 else "non"
            if str(saisie[champ]).strip().lower() == typique:
                continue
        else:
            typique = typiques.get(champ)
            if typique is None or abs(float(saisie[champ]) - typique) < 1e-9:
                continue
        variante[champ] = typique
        champs.append(champ)
        variantes.append(preparer_entree(variante))
    if not variantes:
        return {"augmentent": [], "reduisent": []}

    probas = modele.predict_proba(pd.concat(variantes, ignore_index=True))[:, 1]
    effets = [{"champ": c, "valeur": saisie[c], "ecart": (base - float(p)) * 100} for c, p in zip(champs, probas)]
    augmentent = sorted([e for e in effets if e["ecart"] >= 0.5], key=lambda e: -e["ecart"])[:nombre]
    reduisent = sorted([e for e in effets if e["ecart"] <= -0.5], key=lambda e: e["ecart"])[:nombre]
    return {"augmentent": augmentent, "reduisent": reduisent}
