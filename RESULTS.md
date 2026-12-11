# Verification record · 11 December 2026

[Main workflow at d97f6fa](https://github.com/bckish/fintech-capstone-lab/actions/runs/48779829904) passed all five jobs. The earlier Falco registry download returned HTTP 429. The subsequent full run installed the plugin and verified the event. The local Docker daemon was stopped, so container evidence comes from GitHub runners.

| Module | Confirmed area | Executable evidence | Boundary |
|---|---|---|---|
| 3 | 1. Terraform environments | infra/environments/verify.sh checked eight distinct fixture subnets across dev, QA, UAT and prod. | Mock plans only. No account vending, transit routing, real endpoints or organization controls. |
| 2, 6 | 2. FinTech architecture | smoke.py verified checkout, ledger, payment, notification, model scoring, replay and validation. | Synthetic transactions. SQLite and Kafka are optional. No MySQL, MongoDB or Valkey cluster. |
| 4 | 3. EKS | Six Terraform tests covered private access, invalid inputs and managed node bounds. | No EKS upgrade, GPU workload or disaster recovery run. |
| 1, 5 | 4. GitHub Actions and DevSecOps | CI built the five containers, ran 17 root and six planner tests, linted Helm and checked Python source. | No SonarQube, Kubesec or external vulnerability scan in this run. |
| 5, 6 | 5. Argo CD and Rollouts | chart/ renders the services. integrations/application.yaml and rollout.yaml exercise separate delivery patterns. | Helm lint passed. Sync and promotion require controllers. |
| 4, 6 | 6. Vault, Calico and Falco | Falco detected the synthetic audit event and Sidekick forwarded the alert. | Vault policy and isolated CNI fixtures were not applied. |
| 4 | 7. Observability | Alloy shipped two events. Grafana queried Loki for one error. OpenSearch retained three unique event IDs after replay. | Local containers only. |
| 4, 6 | 8. Karpenter, KEDA and Kubecost | karpenter/ and recommend.py test planning. controls.scale checks a 1–8 replica bound. | No controller provisioning, bill or savings claim. |
| 8 | 9. Kubernetes diagnosis and remediation | rehearsal.py checks median deviations and a crash reason before proposing an image rollback. | Offline heuristic with a synthetic pod summary. No AWS agent, Kiro, automatic PR or cluster write. |
| 7 | 10. Airflow, DVC and Feast | Two DVC stages ran, then skipped unchanged inputs. CI materialized 800 rows and queried a feature for account 1. | The Feast check used an independent Parquet export. |
| 7 | 11. MLflow and Kubeflow | Local SQLite tracking round-tripped metrics and model bytes. CI compiled the pipeline with a recall gate. | No remote registry or cluster run. |
| 7 | 12. KServe and Istio | Unit tests exercised the V1-compatible prediction path and invalid requests. | Standard-mode manifest and mesh policies were not applied. |
| 7 | 13. OpenTelemetry and whylogs | CI emitted a console span and generated a batch summary. Local tests checked drift windows. | No production stream or remote collector. |
| 9, 10 | 14. AI review and AWS governance | controls.py combines naive Bayes and AST findings. governance.py and rehearsal.py test redaction, event replay and version-specific isolation. | Educational classifier, synthetic Macie input and local SQLite only. No CodeRabbit, live Comprehend or S3 changes. |

The seed-42 model used 640 training and 160 holdout rows. Local accuracy was 95.625% and recall was 97.10% on those synthetic examples. These figures do not estimate real fraud performance.

## Extended checks

* [Tracing and Kafka job](https://github.com/bckish/fintech-capstone-lab/actions/runs/48780227554/job/149966424462) passed. Grafana reported the success and conflict counters. Jaeger returned seven successful-path spans and five conflict-path spans. Payment survived a restart while Kafka was unavailable. The same order with a conflicting amount returned HTTP 409. Duplicate delivery produced one durable ledger entry.
* The first Airflow test invoked the factory instead of its DAG instance. The [corrected Airflow run](https://github.com/bckish/fintech-capstone-lab/actions/runs/48780464141) passed both snapshot and row-count tasks and verified the Parquet output. It ran separately from the Feast test.
