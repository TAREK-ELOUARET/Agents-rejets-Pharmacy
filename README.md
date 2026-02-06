# Agent IA — Rejets RO/AMC (Winpharma-ready) — Application complète (squelette prêt à brancher)

Ce dépôt fournit une **application complète** (API + worker + DB + dashboard) pour gérer automatiquement des rejets de facturation
(RO/AMC), **sans dépendre des accès Winpharma** pour le moment : tout ce qui touche Winpharma est encapsulé derrière des **adapters**
à compléter dès que les accès/API seront fournis.

## Ce que vous avez déjà prêt (avant accès Winpharma)
- Modèle de données complet : Rejet, Actions, Audit Trail, Rollback snapshots, Boucles/alertes
- Moteur de décision (Famille 1..4 + Priorités P1..P4) basé sur règles **paramétrables**
- Anti-doublon (hard rule) + détection de boucles (>=3) + blocage renvoi si pièce manquante
- Plan d’actions : corriger / demander pièce / relancer organisme / incident technique / arbitrage
- Dashboard minimal (web) + endpoints API + reporting quotidien
- Mode "dry-run" par défaut : aucune action de renvoi/SMS/email n’est envoyée tant que `ENABLE_SENDING=false`

## Ce que vous brancherez plus tard (quand le client donne accès)
- `integrations/winpharma/adapter.py` : lecture/écriture factures, statuts, champs patient, journaux télétransmission
- `integrations/noemie/parser.py` & `integrations/amc/parser.py` : parsing réel des retours (fichiers/flux)
- `integrations/sms/provider.py` & `integrations/email/sender.py` : fournisseurs SMS/email (Twilio, MessageBird, SMTP, etc.)

---

## Quickstart (Docker)
Prereqs: Docker + Docker Compose.

```bash
docker compose up --build
```

- API: http://localhost:8000
- Dashboard: http://localhost:8000/ui
- OpenAPI: http://localhost:8000/docs
- Health: http://localhost:8000/health

### Seed de données de test
Dans un autre terminal:

```bash
docker compose exec api python -m scripts.seed_sample_data
```

Puis allez sur `/ui` pour voir les rejets et lancer un traitement.

---

## Variables d’environnement
Copiez `.env.example` -> `.env` (docker-compose le charge automatiquement)

- `ENABLE_SENDING=false` (par défaut)
- `LLM_MODE=off|mock|openai` (par défaut `mock`)
- `DATABASE_URL=postgresql+psycopg://app:app@db:5432/app`
- `REDIS_URL=redis://redis:6379/0`

---

## Parcours fonctionnel (simplifié)
1) Ingestion d’un rejet (fichier, API, batch) -> normalisation -> insertion DB + audit
2) Décision: Famille (1..4) + Priorité (P1..P4) + checklist -> plan d’actions
3) Exécution: appliquée en **mode sécurisé** (dry-run tant que pas validé)
4) Suivi: statut + relances + alertes + reporting
5) Rollback: revenir à l’état précédent (snapshots)

---

## Structure du repo
- `apps/api` : API FastAPI + UI
- `apps/worker` : worker (Celery) pour batch / traitements asynchrones
- `domain` : objets métiers + moteur décisionnel
- `db` : modèles SQLAlchemy + sessions
- `integrations` : adapters (Winpharma, NOEMIE, AMC, SMS, Email)
- `services` : ingestion, processing, anti-doublon, rollback
- `scripts` : seed / outils

---

## Roadmap “quand l’API Winpharma arrive”
1) Compléter `WinpharmaAdapter` (read/write)
2) Implémenter les triggers réels (webhook/polling)
3) Remplacer `mock parsers` par parseurs NOEMIE/AMC réels
4) Activer `ENABLE_SENDING=true` + config SMS/Email
5) UAT sur 50–200 cas réels + tuning des règles

---

## Licence
Proposé comme base de travail interne.
