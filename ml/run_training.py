"""Train the source-specific model and preserve its limitations."""
import hashlib
import logging

import joblib
import sklearn

from acquisition.common import ROOT, configure_logging, timestamp, write_json
from ml.evaluate import eligibility_figure, evaluate, figures
from ml.prepare_data import BASE, TARGET, domain, prepare, retrieve, select_features
from ml.train import MODELS, SEED, split, train

LIMITATIONS = [
    "Montant price_dzd du CSV fourni : nature du prix, provenance et transaction non vérifiées. Aucune valeur d’expertise officielle.",
    "Le modèle reproduit les relations internes du fichier, potentiellement synthétique ; sa validité sur le marché réel reste inconnue.",
    "Les annonces Lkeria et le second CSV restent séparés, faute de bases de prix comparables. Les codes de type et de wilaya du CSV sont interprétés provisoirement.",
    "Les importances mesurent une contribution prédictive, sans preuve de causalité.",
    "La densité de population est indisponible dans le référentiel actuel.",
]


def run(raw, results=ROOT / "results", models=ROOT / "models", scope="original"):
    eligible, audit = prepare(raw, scope)
    suffix = "_sale" if scope=="sale" else ""
    limitations = LIMITATIONS.copy() if scope=="original" else [
        "Prix total demandé des ventes résidentielles, unités confirmées par le fournisseur du CSV et annonces Lkeria.",
        "Origine et représentativité du CSV non établies, fort déséquilibre géographique. Les montants sont indicatifs.",
        "Les enregistrements rapprochés sont groupés par localisation, type et surface avant le partitionnement.",
        "Les informations facultatives manquantes sont imputées dans la chaîne; aucune variable issue du prix n'est utilisée.",
        "Aucune expertise officielle ni causalité ne peut être déduite.",
    ]
    digest = hashlib.sha256(eligible.to_csv(index=False).encode("utf-8")).hexdigest()
    metadata = {"status": "insufficient_data", "training_id": digest, "training_date": None,
                "evaluated_at": timestamp(), "sklearn_version": sklearn.__version__, "seed": SEED,
                "target": TARGET, "audit": audit, "training_rows": 0, "testing_rows": 0,
                "features": select_features(eligible) if len(eligible) else BASE,
                "selected_model": None, "models": {name: None for name in MODELS},
                "subgroups": {}, "scope":scope, "limitations": limitations}
    metadata["domain"] = domain(eligible, metadata["features"])
    partitions = split(eligible)
    importance = {"status": "insufficient_data", "method": None, "features": []}
    if partitions is None:
        metadata["limitations"].insert(0, "Effectifs insuffisants pour un test indépendant et une validation croisée par groupes.")
        # A stale local artifact is never served when this metadata says unavailable.
        logging.warning("Training blocked: %d eligible rows, %d groups", audit["eligible_rows"], audit["independent_groups"])
    else:
        training, testing = partitions
        features, estimators, scores, selected = train(training)
        scores, groups, values, actual, predicted = evaluate(training, testing, features, estimators, scores, selected)
        metadata.update(status="ready", training_date=timestamp(), features=features, selected_model=selected,
                        training_rows=len(training), testing_rows=len(testing), training_groups=int(training.group.nunique()),
                        testing_groups=int(testing.group.nunique()), models=scores, subgroups=groups,
                        domain=domain(training, features))
        importance = {"status": "ready", "method": "permutation_mae_on_test", "features": values}
        models.mkdir(parents=True, exist_ok=True)
        temporary = models / f"price_model{suffix}.joblib.tmp"
        joblib.dump({"training_id": digest, "model": estimators[selected]}, temporary, compress=3)
        temporary.replace(models / f"price_model{suffix}.joblib")
        figures(results / "figures", scores, values, actual, predicted, suffix=suffix)
        logging.info("Selected %s using training-only CV; test size %d", selected, len(testing))
    eligibility_figure(results / "figures", audit, suffix=suffix)
    write_json(results / f"ml_metrics{suffix}.json", metadata)
    write_json(results / f"feature_importance{suffix}.json", importance)
    return metadata


def main():
    configure_logging("ml")
    raw = retrieve()
    for scope in ("original","sale"):
        result=run(raw,scope=scope)
        logging.info("%s model status: %s",scope,result["status"])


if __name__ == "__main__":
    main()
