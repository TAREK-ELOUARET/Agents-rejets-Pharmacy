from __future__ import annotations
from domain.rules.base import Rule
from domain.enums import RejectFamily, Priority, RejectStatus, ActionType, RejectEmitter
from domain.models import RejectPayload, Decision, ActionItem
from datetime import datetime, timedelta

# NOTE: This catalog is a starter. You will enrich it with real Winpharma/NOEMIE/AMC codes.
# Rule ordering matters (first match wins). Keep "hard" rules early.

def _match_any_keywords(keywords: list[str]):
    def _m(code: str, label: str, emitter: RejectEmitter) -> bool:
        return any(k in label for k in keywords)
    return _m

def _apply_droits(rej: RejectPayload) -> Decision:
    checklist = [
        "Vérifier NIR/champs équivalents et date de naissance",
        "Vérifier assuré vs ayant-droit + rang si présent",
        "Vérifier période de droits vs date de soins",
        "Vérifier présence attestation / mise à jour carte",
    ]
    actions = [
        ActionItem(
            type=ActionType.REQUEST_PATIENT_DOC,
            title="Demander pièce patient (attestation / mise à jour carte)",
            payload={"missing": "attestation / carte à jour"},
            due_at=datetime.utcnow() + timedelta(days=2),
            blocking=True,
        ),
        ActionItem(
            type=ActionType.SET_REMINDER,
            title="Relance patient si pas de réponse",
            payload={"after_days": 3},
            due_at=datetime.utcnow() + timedelta(days=5),
            blocking=False,
        )
    ]
    return Decision(
        family=RejectFamily.DROITS_FILIATION,
        priority=Priority.P2_ATTENTE_PATIENT,
        status=RejectStatus.QUALIFIED_WAIT_PATIENT,
        rationale="Rejet probable lié aux droits/filiation. Pièce/confirmation patient requise avant renvoi.",
        checklist=checklist,
        actions=actions,
    )

def _apply_organismes(rej: RejectPayload) -> Decision:
    checklist = [
        "RO: vérifier caisse/régime/centre/codes",
        "AMC: vérifier identifiant AMC / convention / contrat / validité",
        "Vérifier source (carte mutuelle scannée / historique)",
    ]
    actions = [
        ActionItem(
            type=ActionType.CONTACT_ORGANISM,
            title="Demander clarification organisme (RO/AMC)",
            payload={"subject": f"Clarification dossier {rej.invoice_id}", "motif": rej.reject_label},
            due_at=datetime.utcnow() + timedelta(days=2),
            blocking=True,
        ),
        ActionItem(
            type=ActionType.SET_REMINDER,
            title="Relance organisme",
            payload={"after_days": 5},
            due_at=datetime.utcnow() + timedelta(days=7),
        )
    ]
    return Decision(
        family=RejectFamily.ORGANISMES,
        priority=Priority.P3_ATTENTE_ORGANISME,
        status=RejectStatus.QUALIFIED_WAIT_ORGANISM,
        rationale="Rejet lié au paramétrage/organisme. Clarification côté RO/AMC requise.",
        checklist=checklist,
        actions=actions,
    )

def _apply_prescription(rej: RejectPayload) -> Decision:
    checklist = [
        "Vérifier date ordonnance",
        "Vérifier prescripteur (RPPS/ADELI si requis)",
        "Vérifier mentions obligatoires + scan ordonnance",
        "Cohérence délivrance vs prescription (quantité/renouvellement/substitution)",
    ]
    actions = [
        ActionItem(
            type=ActionType.REQUEST_PATIENT_DOC,
            title="Demander ordonnance conforme / régularisation",
            payload={"missing": "ordonnance conforme / scan"},
            due_at=datetime.utcnow() + timedelta(days=2),
            blocking=True,
        )
    ]
    return Decision(
        family=RejectFamily.PRESCRIPTION,
        priority=Priority.P2_ATTENTE_PATIENT,
        status=RejectStatus.QUALIFIED_WAIT_PATIENT,
        rationale="Rejet lié à la conformité ordonnance/prescripteur. Régularisation requise avant renvoi.",
        checklist=checklist,
        actions=actions,
    )

def _apply_tech(rej: RejectPayload) -> Decision:
    checklist = [
        "Vérifier journal d'envoi (lot, horodatage)",
        "Vérifier accusés reçus",
        "Détection doublon (déjà accepté/transmis)",
        "Identifier panne récurrente transport/serveur",
    ]
    actions = [
        ActionItem(
            type=ActionType.TECH_RETRY,
            title="Préparer renvoi technique (reconstituer lot / retry)",
            payload={"mode": "retry"},
            due_at=datetime.utcnow() + timedelta(hours=1),
            blocking=False,
        )
    ]
    return Decision(
        family=RejectFamily.TECHNIQUE,
        priority=Priority.P4_INCIDENT_TECH,
        status=RejectStatus.QUALIFIED_TECH,
        rationale="Rejet technique (lot/accusé/transport). Tentative de renvoi technique planifiée.",
        checklist=checklist,
        actions=actions,
    )

RULE_CATALOG: list[Rule] = [
    Rule(
        name="droits_filiation_keywords",
        family=RejectFamily.DROITS_FILIATION,
        match=_match_any_keywords(["droit", "assuré", "ayant", "nir", "carte vitale", "vitale", "naissance"]),
        apply_fn=_apply_droits,
        description="Droits / filiation bénéficiaire"
    ),
    Rule(
        name="organismes_keywords",
        family=RejectFamily.ORGANISMES,
        match=_match_any_keywords(["mutuelle", "amc", "convention", "contrat", "organisme", "caisse", "régime", "centre"]),
        apply_fn=_apply_organismes,
        description="Organismes RO/AMC"
    ),
    Rule(
        name="prescription_keywords",
        family=RejectFamily.PRESCRIPTION,
        match=_match_any_keywords(["ordonnance", "prescripteur", "rpps", "adeli", "mention", "date ordonnance"]),
        apply_fn=_apply_prescription,
        description="Conformité prescription"
    ),
    Rule(
        name="tech_keywords",
        family=RejectFamily.TECHNIQUE,
        match=_match_any_keywords(["lot", "accusé", "transmission", "serveur", "doublon", "erreur technique", "transport"]),
        apply_fn=_apply_tech,
        description="Télétransmission technique"
    ),
]
