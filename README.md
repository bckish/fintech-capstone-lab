# FinTech capstone lab

Independent reconstruction of Wezva modules 1–10 using synthetic data. This combines earlier bckish implementations with a new integration harness, UAT fixture, feature workflow, review classifier, incident checks and privacy rehearsal. It is separate from the original bootcamp submissions. See [source revisions](SOURCES.md) and [verification and gaps](RESULTS.md).

## Start offline

Python 3.11+ with a free loopback socket is enough for the first four commands. No account, cluster or cloud credentials required.

```sh
python3 -m unittest
python3 -m unittest discover -s karpenter
python3 rehearsal.py
python3 controls.py *.py integrations/*.py
```

The rehearsal isolates version 2 in a temporary SQLite database, suppresses the repeated event and prints a reviewable payment patch. It never submits that patch. The code review demo learns token frequencies from ten labeled Python snippets. Expect false positives. Only selected AST checks block CI. It cannot certify code safety.

## Checkout path

```mermaid
flowchart LR
  Browser -->|localhost 18087| Checkout
  Checkout -->|parallel| Ledger
  Checkout -->|parallel| Fraud
  Checkout --> Payment
  Checkout --> Notification
  Payment -. optional durable mode .-> SQLite
  SQLite -. outbox .-> Kafka
```

With a local Docker Engine and Compose v2, run the disposable stack from this directory. Builds need network access for public images and packages. Use synthetic orders only. The checkout requests a score for demonstration and does not authorize real payments.

```sh
docker compose -p capstone-demo up -d --build
python3 smoke.py
docker compose -p capstone-demo down
```

Stop the demo before running either optional script. Both use port 18087 and remove only their disposable Compose project volumes. Run them sequentially against a local Docker context.

```sh
bash scripts/verify-outbox.sh
bash scripts/verify-observability.sh
bash integrations/alloy-loki/verify.sh
bash integrations/fluentd-opensearch/verify.sh
bash integrations/falco/verify.sh
```

## Four isolated environment fixtures

Terraform 1.7+, the locked AWS provider and Helm are required. Provider installation uses the network. All tests use a mock provider. No backend, account or real subnet IDs are required.

```sh
terraform -chdir=infra init -backend=false
terraform -chdir=infra test
bash infra/environments/verify.sh
helm lint chart
helm template fintech chart
```

Do not apply these examples. Live use requires separate accounts and state, IAM review, private subnets in distinct zones, supported EKS versions, budgets and an approved network design. Karpenter examples need matching controller CRDs. The optional helper scripts under karpenter modify disposable Kind clusters and are outside the default tests.

## Model lifecycle

```mermaid
flowchart TD
  Generator --> Snapshot
  Snapshot --> Profile[whylogs and OpenTelemetry]
  Generator --> Train
  Train --> MLflow
  Train --> API[Local prediction API]
  API --> Drift[Windowed PSI]
  Airflow --> Parquet --> Feast
  Kubeflow --> TrainingContainer --> RecallGate
```

Snapshot and training use the same seeded generator independently. Feast is an isolated feature retrieval exercise. The deployed-style endpoint does not read the Feast store. Run tracking in a fresh scratch directory with Python 3.13 and the packages pinned in requirements-tracking.txt.

```sh
scratch=$(mktemp -d)
cp model.py features.py dvc.yaml track.py requirements-tracking.txt "$scratch/"
cd "$scratch"
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements-tracking.txt
dvc init --no-scm
dvc repro
dvc repro
python track.py model.json tracking
python serve.py
```

The API binds to 127.0.0.1:8080 by default. From another terminal try the following.

```sh
curl -fsS -H 'Content-Type: application/json' -d '{"instances":[[0.4,0.5,0.3]]}' http://127.0.0.1:8080/v1/models/synthetic-fraud:predict
```

## Integration boundaries

[Controller and data prerequisites](integrations/README.md) detail the separate fixtures. [Push checks](.github/workflows/check.yml) and [manual probes](.github/workflows/extended.yml) use ephemeral runners. No cloud login, repository write permission or external AI service is required.
