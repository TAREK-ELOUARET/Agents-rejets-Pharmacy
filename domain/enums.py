from enum import StrEnum


class RejectEmitter(StrEnum):
    RO = "RO"
    AMC = "AMC"


class RejectFamily(StrEnum):
    DROITS_FILIATION = "famille_1_droits_filiation"
    ORGANISMES = "famille_2_organismes"
    PRESCRIPTION = "famille_3_prescription"
    TECHNIQUE = "famille_4_technique"
    UNKNOWN = "unknown"


class Priority(StrEnum):
    P1_CORRIGEABLE = "P1_corrigeable_immediat"
    P2_ATTENTE_PATIENT = "P2_attente_patient"
    P3_ATTENTE_ORGANISME = "P3_attente_organisme"
    P4_INCIDENT_TECH = "P4_incident_technique"


class RejectStatus(StrEnum):
    NEW = "nouveau_rejet"
    QUALIFIED_FIXABLE = "qualifie_corrigeable"
    QUALIFIED_WAIT_PATIENT = "qualifie_attente_patient"
    QUALIFIED_WAIT_ORGANISM = "qualifie_attente_organisme"
    QUALIFIED_TECH = "qualifie_incident_technique"
    FIXED_READY = "corrige_pret_a_renvoyer"
    RESUBMITTED = "renvoye_en_suivi"
    CLOSED_ACCEPTED = "accepte_clos"
    BLOCKED_ARBITRATE = "bloque_a_arbitrer"
    IN_FOLLOW_UP = "en_suivi"


class ActionType(StrEnum):
    PROPOSE_CORRECTION = "propose_correction"
    REQUEST_PATIENT_DOC = "request_patient_doc"
    CONTACT_ORGANISM = "contact_organism"
    RESUBMIT = "resubmit"
    TECH_RETRY = "tech_retry"
    ALERT_PHARMACIST = "alert_pharmacist"
    SET_REMINDER = "set_reminder"
    NO_ACTION = "no_action"


class AuditEventType(StrEnum):
    CREATED = "created"
    UPDATED = "updated"
    ACTION_PLANNED = "action_planned"
    ACTION_EXECUTED = "action_executed"
    ROLLBACK = "rollback"
    DUPLICATE_BLOCKED = "duplicate_blocked"
    LOOP_ALERT = "loop_alert"
