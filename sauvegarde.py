"""Sauvegarde de la progression dans sauvegarde.json (une partie par difficulté)."""
import copy
import json
import os

FICHIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sauvegarde.json")

NOUVELLE = {
    "niveau_max": 1, "niveau": 1, "pierre": -1, "commence": False,
    "or": 50, "xp": 0, "potions": 2, "fragments": 0, "arme": 0,
    "rangs": {"vie": 0, "force": 0, "cris": 0, "recharge": 0},
    "pouvoirs": [], "coffres": [], "barrieres": [], "termines": [],
}


def charger():
    donnees = {"difficulte": "moyen"}
    try:
        with open(FICHIER, encoding="utf-8") as f:
            lu = json.load(f)
        if isinstance(lu, dict):
            donnees.update(lu)
    except (OSError, ValueError):
        pass                                    # pas encore de sauvegarde, ou fichier abîmé
    for difficulte in ("facile", "moyen", "difficile"):
        partie = copy.deepcopy(NOUVELLE)
        if isinstance(donnees.get(difficulte), dict):
            partie.update(donnees[difficulte])
        donnees[difficulte] = partie
    if donnees["difficulte"] not in ("facile", "moyen", "difficile"):
        donnees["difficulte"] = "moyen"
    return donnees


def enregistrer(donnees):
    """Écrit d'abord un fichier provisoire : une coupure ne peut pas abîmer la sauvegarde."""
    try:
        with open(FICHIER + ".tmp", "w", encoding="utf-8") as f:
            json.dump(donnees, f, ensure_ascii=False, indent=1)
        os.replace(FICHIER + ".tmp", FICHIER)
        return True
    except OSError:
        return False
