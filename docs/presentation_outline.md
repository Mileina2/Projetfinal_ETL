# Plan de présentation (5-7 minutes)

Slide 1 — Titre
- Titre du projet, nom, cours, date

Slide 2 — Cas d'usage
- Problème résolu et sources de données (Open-Meteo)

Slide 3 — Architecture
- Diagramme d'architecture (schéma des composants)

Slide 4 — Démo pipeline
- Extraction -> Load -> Transform -> Streaming -> Dashboard

Slide 5 — Dashboard
- Montrer visuals en direct (Streamlit)

Slide 6 — Idempotence & orchestration
- Upserts, staging, Airflow DAG, retries

Slide 7 — Résultats & Conclusion
- Limitations, améliorations futures

Notes pour la démo
- Démarrer `docker-compose up -d`
- Lancer consumer et producer si besoin
- Ouvrir Streamlit et Airflow
