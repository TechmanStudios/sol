# =============================================================================
# SOL Engine — Google Cloud Terraform Infrastructure (`deploy/gcp/terraform`)
# =============================================================================

locals {
  state_bucket_name    = "${var.project_id}-sol-state"
  artifact_bucket_name = "${var.project_id}-sol-artifacts"
  bq_dataset_id        = "sol_telemetry"
  ar_repo_id           = "sol-engine"
  ar_base_uri          = "${var.region}-docker.pkg.dev/${var.project_id}/${local.ar_repo_id}"
  dashboard_image_uri  = "${local.ar_base_uri}/sol-dashboard:${var.image_tag}"
  core_image_uri       = "${local.ar_base_uri}/sol-core-runner:${var.image_tag}"
  exciton_image_uri    = "${local.ar_base_uri}/sol-exciton-runner:${var.image_tag}"

  base_services = toset([
    "aiplatform.googleapis.com",
    "artifactregistry.googleapis.com",
    "batch.googleapis.com",
    "bigquery.googleapis.com",
    "cloudbuild.googleapis.com",
    "cloudscheduler.googleapis.com",
    "cloudtasks.googleapis.com",
    "cloudtrace.googleapis.com",
    "compute.googleapis.com",
    "iam.googleapis.com",
    "iamcredentials.googleapis.com",
    "logging.googleapis.com",
    "monitoring.googleapis.com",
    "run.googleapis.com",
    "secretmanager.googleapis.com",
    "storage.googleapis.com",
    "sts.googleapis.com",
    "telemetry.googleapis.com",
    "workflowexecutions.googleapis.com",
    "workflows.googleapis.com",
  ])

  optional_services = toset(concat(
    var.enable_direct_iap ? ["iap.googleapis.com"] : [],
    var.billing_account_id != "" ? ["billingbudgets.googleapis.com"] : [],
  ))

  enabled_services = setunion(local.base_services, local.optional_services)

  queues = {
    "sol-core-q"             = "Serializes autonomous SOL Core, Cortex, Hippocampus, and Self-Train runs"
    "sol-rsi-q"              = "Serializes persistent Recursive Self-Improvement (RSI) cycles"
    "sol-exciton-snowball-q" = "Serializes Frontier_OS / Exciton-MoA snowball & governance runs"
  }

  schedules = {
    "sol-hippocampus-consolidation" = {
      cron  = "17 */6 * * *"
      queue = "sol-core-q"
      input = {
        suite        = "hippocampus"
        budget_hours = 0.5
        tier         = "cloud_run_job"
      }
    }
    "sol-pipeline-nightly" = {
      cron  = "0 2 * * *"
      queue = "sol-core-q"
      input = {
        suite        = "pipeline"
        budget_hours = 1.0
        tier         = "cloud_run_job"
        extra_args   = ["--cycles", "3"]
      }
    }
    "sol-cortex-overnight" = {
      cron  = "0 3 * * *"
      queue = "sol-core-q"
      input = {
        suite        = "cortex"
        budget_hours = 1.5
        tier         = "cloud_run_job"
      }
    }
    "sol-self-train-nightly" = {
      cron  = "0 4 * * *"
      queue = "sol-core-q"
      input = {
        suite        = "self-train"
        budget_hours = 1.5
        tier         = "cloud_run_job"
        extra_args   = ["--self-train-mode", "full", "--generations", "3", "--budget-hours", "1.0"]
      }
    }
    "sol-self-train-weekly-soak" = {
      cron  = "0 5 * * 0"
      queue = "sol-core-q"
      input = {
        suite             = "self-train"
        budget_hours      = 6.0
        tier              = "spot_batch"
        spot_machine_type = var.spot_machine_type
        extra_args        = ["--self-train-mode", "overnight", "--generations", "12", "--budget-hours", "6.0"]
      }
    }
    "sol-rsi-scheduled" = {
      cron  = "30 */6 * * *"
      queue = "sol-rsi-q"
      input = {
        suite        = "rsi"
        budget_hours = 1.0
        tier         = "cloud_run_job"
        extra_args   = ["--cycles", "3", "--rsi-mode", "persistent"]
      }
    }
    "exciton-snowball-pulse" = {
      cron  = "0 */4 * * *"
      queue = "sol-exciton-snowball-q"
      input = {
        suite        = "exciton-pulse"
        budget_hours = 0.75
        tier         = "cloud_run_job"
      }
    }
    "exciton-snowball-daily" = {
      cron  = "0 6 * * *"
      queue = "sol-exciton-snowball-q"
      input = {
        suite        = "exciton-daily"
        budget_hours = 1.5
        tier         = "cloud_run_job"
      }
    }
    "exciton-snowball-drift" = {
      cron  = "30 7 * * *"
      queue = "sol-exciton-snowball-q"
      input = {
        suite        = "exciton-drift"
        budget_hours = 0.5
        tier         = "cloud_run_job"
      }
    }
    "exciton-snowball-consumers" = {
      cron  = "0 8 * * *"
      queue = "sol-exciton-snowball-q"
      input = {
        suite        = "exciton-consumers"
        budget_hours = 0.5
        tier         = "cloud_run_job"
      }
    }
    "exciton-snowball-governance" = {
      cron  = "0 9 * * 1"
      queue = "sol-exciton-snowball-q"
      input = {
        suite        = "exciton-governance"
        budget_hours = 0.5
        tier         = "cloud_run_job"
      }
    }
    "exciton-snowball-promotion" = {
      cron  = "30 9 * * 1"
      queue = "sol-exciton-snowball-q"
      input = {
        suite        = "exciton-promotion"
        budget_hours = 0.5
        tier         = "cloud_run_job"
      }
    }
    "exciton-snowball-lessons" = {
      cron  = "0 10 * * 1"
      queue = "sol-exciton-snowball-q"
      input = {
        suite        = "exciton-lessons"
        budget_hours = 0.5
        tier         = "cloud_run_job"
      }
    }
    "exciton-snowball-advisory" = {
      cron  = "30 10 * * 1"
      queue = "sol-exciton-snowball-q"
      input = {
        suite        = "exciton-advisory"
        budget_hours = 0.5
        tier         = "cloud_run_job"
      }
    }
    "exciton-repro-baseline" = {
      cron  = "0 9 * * 2"
      queue = "sol-exciton-snowball-q"
      input = {
        suite        = "exciton-repro"
        budget_hours = 1.0
        tier         = "cloud_run_job"
      }
    }
    "exciton-snowball-decision-report" = {
      cron  = "0 9 * * 3"
      queue = "sol-exciton-snowball-q"
      input = {
        suite        = "exciton-decision-report"
        budget_hours = 0.5
        tier         = "cloud_run_job"
      }
    }
    "exciton-snowball-decision-monitor" = {
      cron  = "30 9 * * 3"
      queue = "sol-exciton-snowball-q"
      input = {
        suite        = "exciton-decision-monitor"
        budget_hours = 0.5
        tier         = "cloud_run_job"
      }
    }
  }
}

# -----------------------------------------------------------------------------
# 1. Project Metadata & APIs
# -----------------------------------------------------------------------------
data "google_project" "current" {
  project_id = var.project_id
}

resource "google_project_service" "apis" {
  for_each           = local.enabled_services
  project            = var.project_id
  service            = each.value
  disable_on_destroy = false
}

# -----------------------------------------------------------------------------
# 2. Dedicated Least-Privilege Service Accounts
# -----------------------------------------------------------------------------
resource "google_service_account" "dashboard" {
  account_id   = "sol-dashboard-sa"
  display_name = "SOL Telemetry Dashboard Service Account"
  description  = "Read-only state/ledger access and OTLP trace export for Cloud Run sol-dashboard"
  depends_on   = [google_project_service.apis["iam.googleapis.com"]]
}

resource "google_service_account" "runner" {
  account_id   = "sol-runner-sa"
  display_name = "SOL Autonomous Pipeline & Batch Runner Service Account"
  description  = "Executes Cloud Run Jobs and Spot Batch VMs with Vertex AI, GCS state, BigQuery, and curated Git push"
  depends_on   = [google_project_service.apis["iam.googleapis.com"]]
}

resource "google_service_account" "scheduler" {
  account_id   = "sol-scheduler-sa"
  display_name = "SOL Scheduler, Tasks & Workflows Orchestrator Service Account"
  description  = "Enqueues Cloud Tasks and executes Cloud Workflows sol-dispatcher"
  depends_on   = [google_project_service.apis["iam.googleapis.com"]]
}

# Project-level roles for Dashboard SA
resource "google_project_iam_member" "dashboard_roles" {
  for_each = toset([
    "roles/bigquery.jobUser",
    "roles/cloudtrace.agent",
    "roles/logging.logWriter",
    "roles/monitoring.metricWriter",
  ])
  project = var.project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.dashboard.email}"
}

# Project-level roles for Runner SA (Vertex AI ADC + Observability + Batch reporting)
resource "google_project_iam_member" "runner_roles" {
  for_each = toset([
    "roles/aiplatform.user",
    "roles/batch.agentReporter",
    "roles/bigquery.jobUser",
    "roles/cloudtrace.agent",
    "roles/logging.logWriter",
    "roles/monitoring.metricWriter",
  ])
  project = var.project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.runner.email}"
}

# Project-level roles for Scheduler/Workflows SA
resource "google_project_iam_member" "scheduler_roles" {
  for_each = toset([
    "roles/batch.jobsEditor",
    "roles/cloudtasks.enqueuer",
    "roles/logging.logWriter",
    "roles/run.developer",
    "roles/workflows.invoker",
  ])
  project = var.project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.scheduler.email}"
}

# Allow Scheduler SA to attach Runner SA to Cloud Batch / Cloud Run Jobs,
# and attach itself to Cloud Tasks OAuth HTTP targets.
resource "google_service_account_iam_member" "scheduler_act_as_runner" {
  service_account_id = google_service_account.runner.name
  role               = "roles/iam.serviceAccountUser"
  member             = "serviceAccount:${google_service_account.scheduler.email}"
}

resource "google_service_account_iam_member" "scheduler_act_as_self" {
  service_account_id = google_service_account.scheduler.name
  role               = "roles/iam.serviceAccountUser"
  member             = "serviceAccount:${google_service_account.scheduler.email}"
}

# -----------------------------------------------------------------------------
# 3. Artifact Registry & Secret Manager Shell
# -----------------------------------------------------------------------------
resource "google_artifact_registry_repository" "sol_engine" {
  location      = var.region
  repository_id = local.ar_repo_id
  description   = "Container images for SOL Dashboard, Core Runner, and Exciton-MoA Runner"
  format        = "DOCKER"
  labels        = var.labels

  cleanup_policies {
    id     = "delete-older-than-14d"
    action = "DELETE"
    condition {
      older_than = "1209600s"
    }
  }

  cleanup_policies {
    id     = "keep-recent-10"
    action = "KEEP"
    most_recent_versions {
      keep_count = 10
    }
  }

  depends_on = [google_project_service.apis["artifactregistry.googleapis.com"]]
}

resource "google_artifact_registry_repository_iam_member" "runner_pull" {
  location   = google_artifact_registry_repository.sol_engine.location
  repository = google_artifact_registry_repository.sol_engine.name
  role       = "roles/artifactregistry.reader"
  member     = "serviceAccount:${google_service_account.runner.email}"
}

resource "google_secret_manager_secret" "github_pat" {
  secret_id = "sol-github-pat"
  labels    = var.labels

  replication {
    auto {}
  }

  depends_on = [google_project_service.apis["secretmanager.googleapis.com"]]
}

resource "google_secret_manager_secret_iam_member" "runner_github_pat_access" {
  secret_id = google_secret_manager_secret.github_pat.id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.runner.email}"
}

# -----------------------------------------------------------------------------
# 4. Cloud Storage Buckets (`<project>-sol-state` & `<project>-sol-artifacts`)
# -----------------------------------------------------------------------------
resource "google_storage_bucket" "state" {
  name                        = local.state_bucket_name
  location                    = var.region
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  labels                      = var.labels

  versioning {
    enabled = true
  }

  lifecycle_rule {
    condition {
      num_newer_versions = 10
      with_state         = "ARCHIVED"
    }
    action {
      type = "Delete"
    }
  }

  lifecycle_rule {
    condition {
      age                   = 7
      matches_prefix        = ["checkpoints/"]
    }
    action {
      type = "Delete"
    }
  }

  depends_on = [google_project_service.apis["storage.googleapis.com"]]
}

resource "google_storage_bucket" "artifacts" {
  name                        = local.artifact_bucket_name
  location                    = var.region
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  labels                      = var.labels

  lifecycle_rule {
    condition {
      age = 30
    }
    action {
      type          = "SetStorageClass"
      storage_class = "NEARLINE"
    }
  }

  lifecycle_rule {
    condition {
      age = 90
    }
    action {
      type          = "SetStorageClass"
      storage_class = "ARCHIVE"
    }
  }

  depends_on = [google_project_service.apis["storage.googleapis.com"]]
}

resource "google_storage_bucket_iam_member" "runner_state_admin" {
  bucket = google_storage_bucket.state.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.runner.email}"
}

resource "google_storage_bucket_iam_member" "scheduler_state_locks" {
  bucket = google_storage_bucket.state.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.scheduler.email}"
}

resource "google_storage_bucket_iam_member" "runner_artifacts_admin" {
  bucket = google_storage_bucket.artifacts.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.runner.email}"
}

resource "google_storage_bucket_iam_member" "dashboard_state_viewer" {
  bucket = google_storage_bucket.state.name
  role   = "roles/storage.objectViewer"
  member = "serviceAccount:${google_service_account.dashboard.email}"
}

resource "google_storage_bucket_iam_member" "dashboard_artifacts_viewer" {
  bucket = google_storage_bucket.artifacts.name
  role   = "roles/storage.objectViewer"
  member = "serviceAccount:${google_service_account.dashboard.email}"
}

# -----------------------------------------------------------------------------
# 5. BigQuery Telemetry Dataset & 5 Partitioned/Clustered Ledger Tables
# -----------------------------------------------------------------------------
resource "google_bigquery_dataset" "telemetry" {
  dataset_id  = local.bq_dataset_id
  location    = var.region
  description = "SOL Engine & Exciton-MoA structured experiment, dream, RSI, and LLM cost ledgers"
  labels      = var.labels

  depends_on = [google_project_service.apis["bigquery.googleapis.com"]]
}

resource "google_bigquery_dataset_iam_member" "runner_bq_editor" {
  dataset_id = google_bigquery_dataset.telemetry.dataset_id
  role       = "roles/bigquery.dataEditor"
  member     = "serviceAccount:${google_service_account.runner.email}"
}

resource "google_bigquery_dataset_iam_member" "dashboard_bq_viewer" {
  dataset_id = google_bigquery_dataset.telemetry.dataset_id
  role       = "roles/bigquery.dataViewer"
  member     = "serviceAccount:${google_service_account.dashboard.email}"
}

resource "google_bigquery_table" "experiment_records" {
  dataset_id          = google_bigquery_dataset.telemetry.dataset_id
  table_id            = "experiment_records"
  deletion_protection = true
  labels              = var.labels
  clustering          = ["experiment", "mode", "accepted"]

  time_partitioning {
    type  = "DAY"
    field = "ingested_at"
  }

  schema = jsonencode([
    { name = "insert_id", type = "STRING", mode = "REQUIRED" },
    { name = "ingested_at", type = "TIMESTAMP", mode = "REQUIRED" },
    { name = "experiment", type = "STRING", mode = "REQUIRED" },
    { name = "source", type = "STRING", mode = "NULLABLE" },
    { name = "mode", type = "STRING", mode = "NULLABLE" },
    { name = "run_id", type = "STRING", mode = "REQUIRED" },
    { name = "generation", type = "INT64", mode = "NULLABLE" },
    { name = "accepted", type = "BOOL", mode = "REQUIRED" },
    { name = "delta_anchor", type = "FLOAT64", mode = "NULLABLE" },
    { name = "delta_full", type = "FLOAT64", mode = "NULLABLE" },
    { name = "metrics_json", type = "JSON", mode = "NULLABLE" },
    { name = "reason", type = "STRING", mode = "NULLABLE" },
    { name = "summary_path", type = "STRING", mode = "NULLABLE" },
    { name = "knowledge_domains", type = "STRING", mode = "REPEATED" },
    { name = "emergence_signals", type = "STRING", mode = "REPEATED" },
    { name = "unknown_mechanics", type = "STRING", mode = "REPEATED" },
  ])
}

resource "google_bigquery_table" "dream_findings" {
  dataset_id          = google_bigquery_dataset.telemetry.dataset_id
  table_id            = "dream_findings"
  deletion_protection = true
  labels              = var.labels
  clustering          = ["finding_class", "is_stable", "promote_to_canonical"]

  time_partitioning {
    type  = "DAY"
    field = "ingested_at"
  }

  schema = jsonencode([
    { name = "insert_id", type = "STRING", mode = "REQUIRED" },
    { name = "ingested_at", type = "TIMESTAMP", mode = "REQUIRED" },
    { name = "finding_class", type = "STRING", mode = "REQUIRED" },
    { name = "finding_id", type = "STRING", mode = "REQUIRED" },
    { name = "description", type = "STRING", mode = "NULLABLE" },
    { name = "nights", type = "STRING", mode = "REPEATED" },
    { name = "source_sessions", type = "STRING", mode = "REPEATED" },
    { name = "metrics_json", type = "JSON", mode = "NULLABLE" },
    { name = "is_stable", type = "BOOL", mode = "REQUIRED" },
    { name = "promote_to_canonical", type = "BOOL", mode = "REQUIRED" },
  ])
}

resource "google_bigquery_table" "llm_costs" {
  dataset_id          = google_bigquery_dataset.telemetry.dataset_id
  table_id            = "llm_costs"
  deletion_protection = true
  labels              = var.labels
  clustering          = ["model", "role", "task"]

  time_partitioning {
    type  = "DAY"
    field = "timestamp"
  }

  schema = jsonencode([
    { name = "insert_id", type = "STRING", mode = "REQUIRED" },
    { name = "timestamp", type = "TIMESTAMP", mode = "REQUIRED" },
    { name = "model", type = "STRING", mode = "REQUIRED" },
    { name = "role", type = "STRING", mode = "NULLABLE" },
    { name = "task", type = "STRING", mode = "NULLABLE" },
    { name = "input_tokens", type = "INT64", mode = "NULLABLE" },
    { name = "output_tokens", type = "INT64", mode = "NULLABLE" },
    { name = "cost_usd", type = "FLOAT64", mode = "NULLABLE" },
    { name = "latency_sec", type = "FLOAT64", mode = "NULLABLE" },
    { name = "success", type = "BOOL", mode = "REQUIRED" },
  ])
}

resource "google_bigquery_table" "rsi_fitness" {
  dataset_id          = google_bigquery_dataset.telemetry.dataset_id
  table_id            = "rsi_fitness"
  deletion_protection = true
  labels              = var.labels
  clustering          = ["run_id", "mode"]

  time_partitioning {
    type  = "DAY"
    field = "timestamp"
  }

  schema = jsonencode([
    { name = "insert_id", type = "STRING", mode = "REQUIRED" },
    { name = "timestamp", type = "TIMESTAMP", mode = "REQUIRED" },
    { name = "run_id", type = "STRING", mode = "REQUIRED" },
    { name = "cycle_id", type = "INT64", mode = "REQUIRED" },
    { name = "mode", type = "STRING", mode = "NULLABLE" },
    { name = "fitness", type = "FLOAT64", mode = "NULLABLE" },
    { name = "delta_fitness", type = "FLOAT64", mode = "NULLABLE" },
    { name = "experiments_executed", type = "INT64", mode = "NULLABLE" },
    { name = "open_questions", type = "INT64", mode = "NULLABLE" },
    { name = "payload_json", type = "JSON", mode = "NULLABLE" },
  ])
}

resource "google_bigquery_table" "exciton_snowball" {
  dataset_id          = google_bigquery_dataset.telemetry.dataset_id
  table_id            = "exciton_snowball"
  deletion_protection = true
  labels              = var.labels
  clustering          = ["tier", "regime", "paper_trigger"]

  time_partitioning {
    type  = "DAY"
    field = "timestamp"
  }

  schema = jsonencode([
    { name = "insert_id", type = "STRING", mode = "REQUIRED" },
    { name = "timestamp", type = "TIMESTAMP", mode = "REQUIRED" },
    { name = "tier", type = "STRING", mode = "REQUIRED" },
    { name = "regime", type = "STRING", mode = "NULLABLE" },
    { name = "size", type = "STRING", mode = "NULLABLE" },
    { name = "seed", type = "INT64", mode = "NULLABLE" },
    { name = "cycles", type = "INT64", mode = "NULLABLE" },
    { name = "paper_trigger", type = "STRING", mode = "NULLABLE" },
    { name = "coupling_posture", type = "STRING", mode = "NULLABLE" },
    { name = "score", type = "FLOAT64", mode = "NULLABLE" },
    { name = "payload_json", type = "JSON", mode = "NULLABLE" },
  ])
}

# -----------------------------------------------------------------------------
# 6. Tier 1: Scale-to-Zero Live Telemetry Dashboard (`sol-dashboard`)
# -----------------------------------------------------------------------------
resource "google_cloud_run_v2_service" "dashboard" {
  provider             = google-beta
  name                 = "sol-dashboard"
  location             = var.region
  ingress              = "INGRESS_TRAFFIC_ALL"
  launch_stage         = var.enable_direct_iap ? "BETA" : "GA"
  iap_enabled          = var.enable_direct_iap
  deletion_protection  = false
  labels               = var.labels

  template {
    service_account                  = google_service_account.dashboard.email
    session_affinity                 = true
    max_instance_request_concurrency = 80
    timeout                          = "3600s"

    scaling {
      min_instance_count = 0
      max_instance_count = 1
    }

    containers {
      image = local.dashboard_image_uri

      ports {
        name           = "http1"
        container_port = 8080
      }

      resources {
        cpu_idle          = true
        startup_cpu_boost = true
        limits = {
          cpu    = "1"
          memory = "1Gi"
        }
      }

      env {
        name  = "GOOGLE_CLOUD_PROJECT"
        value = var.project_id
      }
      env {
        name  = "SOL_GCP_TELEMETRY"
        value = "true"
      }
      env {
        name  = "SOL_DASHBOARD_IDLE_PAUSE_SEC"
        value = "300"
      }
      env {
        name  = "SOL_GCS_STATE_BUCKET"
        value = google_storage_bucket.state.name
      }
      env {
        name  = "SOL_BQ_DATASET"
        value = google_bigquery_dataset.telemetry.dataset_id
      }

      startup_probe {
        http_get {
          path = "/healthz"
          port = 8080
        }
        initial_delay_seconds = 2
        period_seconds        = 5
        failure_threshold     = 12
      }

      liveness_probe {
        http_get {
          path = "/healthz"
          port = 8080
        }
        period_seconds    = 30
        failure_threshold = 3
      }
    }
  }

  depends_on = [google_project_service.apis["run.googleapis.com"]]
}

# Direct IAP mode: provision IAP Service Agent & grant it roles/run.invoker,
# then grant allowed Techman Studios principals roles/iap.httpsResourceAccessor.
resource "google_project_service_identity" "iap_sa" {
  provider   = google-beta
  count      = var.enable_direct_iap ? 1 : 0
  project    = var.project_id
  service    = "iap.googleapis.com"
  depends_on = [google_project_service.apis["iap.googleapis.com"]]
}

resource "google_cloud_run_v2_service_iam_member" "iap_service_agent_invoker" {
  count    = var.enable_direct_iap ? 1 : 0
  project  = google_cloud_run_v2_service.dashboard.project
  location = google_cloud_run_v2_service.dashboard.location
  name     = google_cloud_run_v2_service.dashboard.name
  role     = "roles/run.invoker"
  member   = "serviceAccount:${google_project_service_identity.iap_sa[0].email}"
}

resource "google_iap_web_cloud_run_service_iam_member" "dashboard_iap_members" {
  provider               = google-beta
  for_each               = var.enable_direct_iap ? toset(var.iap_allowed_members) : toset([])
  project                = google_cloud_run_v2_service.dashboard.project
  location               = google_cloud_run_v2_service.dashboard.location
  cloud_run_service_name = google_cloud_run_v2_service.dashboard.name
  role                   = "roles/iap.httpsResourceAccessor"
  member                 = each.value
}

# IAM Fallback mode (standalone project without GCP Organization):
# Service stays private (`--no-allow-unauthenticated` by default when allUsers is absent)
# and allowed principals receive `roles/run.invoker` for `gcloud run services proxy`.
resource "google_cloud_run_v2_service_iam_member" "dashboard_iam_fallback_invokers" {
  for_each = var.enable_direct_iap ? toset([]) : toset(var.iap_allowed_members)
  project  = google_cloud_run_v2_service.dashboard.project
  location = google_cloud_run_v2_service.dashboard.location
  name     = google_cloud_run_v2_service.dashboard.name
  role     = "roles/run.invoker"
  member   = each.value
}

# -----------------------------------------------------------------------------
# 7. Tier 2: Serverless Cloud Run Jobs (`sol-core-job` & `sol-exciton-job`)
# -----------------------------------------------------------------------------
resource "google_cloud_run_v2_job" "core" {
  name                = "sol-core-job"
  location            = var.region
  deletion_protection = false
  labels              = var.labels

  template {
    task_count = 1

    template {
      service_account = google_service_account.runner.email
      timeout         = "14400s"
      max_retries     = 1

      containers {
        image = local.core_image_uri
        args  = ["--suite", "pipeline", "--cycles", "3"]

        resources {
          limits = {
            cpu    = "2"
            memory = "4Gi"
          }
        }

        env {
          name  = "GOOGLE_CLOUD_PROJECT"
          value = var.project_id
        }
        env {
          name  = "GOOGLE_CLOUD_REGION"
          value = var.region
        }
        env {
          name  = "GOOGLE_CLOUD_LOCATION"
          value = var.vertex_location
        }
        env {
          name  = "SOL_LLM_PROVIDER"
          value = "vertex"
        }
        env {
          name  = "SOL_LLM_MODEL"
          value = var.vertex_model
        }
        env {
          name  = "SOL_GCS_STATE_BUCKET"
          value = google_storage_bucket.state.name
        }
        env {
          name  = "SOL_GCS_ARTIFACT_BUCKET"
          value = google_storage_bucket.artifacts.name
        }
        env {
          name  = "SOL_BQ_DATASET"
          value = google_bigquery_dataset.telemetry.dataset_id
        }
        env {
          name  = "SOL_GCP_TELEMETRY"
          value = "true"
        }
        env {
          name  = "SOL_ENABLE_CURATED_GIT_PUSH"
          value = tostring(var.enable_curated_git_push)
        }
        env {
          name  = "SOL_GITHUB_REPO"
          value = var.github_repo
        }
        env {
          name  = "SOL_EXCITON_GITHUB_REPO"
          value = var.exciton_github_repo
        }
        env {
          name  = "SOL_GITHUB_BRANCH"
          value = var.github_branch
        }
        env {
          name  = "SOL_GITHUB_TOKEN_SECRET"
          value = google_secret_manager_secret.github_pat.secret_id
        }
      }
    }
  }

  depends_on = [google_project_service.apis["run.googleapis.com"]]
}

resource "google_cloud_run_v2_job" "exciton" {
  name                = "sol-exciton-job"
  location            = var.region
  deletion_protection = false
  labels              = var.labels

  template {
    task_count = 1

    template {
      service_account = google_service_account.runner.email
      timeout         = "7200s"
      max_retries     = 1

      containers {
        image = local.exciton_image_uri
        args  = ["--suite", "exciton-pulse"]

        resources {
          limits = {
            cpu    = "2"
            memory = "4Gi"
          }
        }

        env {
          name  = "GOOGLE_CLOUD_PROJECT"
          value = var.project_id
        }
        env {
          name  = "GOOGLE_CLOUD_REGION"
          value = var.region
        }
        env {
          name  = "GOOGLE_CLOUD_LOCATION"
          value = var.vertex_location
        }
        env {
          name  = "SOL_LLM_PROVIDER"
          value = "vertex"
        }
        env {
          name  = "SOL_LLM_MODEL"
          value = var.vertex_model
        }
        env {
          name  = "SOL_GCS_STATE_BUCKET"
          value = google_storage_bucket.state.name
        }
        env {
          name  = "SOL_GCS_ARTIFACT_BUCKET"
          value = google_storage_bucket.artifacts.name
        }
        env {
          name  = "SOL_BQ_DATASET"
          value = google_bigquery_dataset.telemetry.dataset_id
        }
        env {
          name  = "SOL_GCP_TELEMETRY"
          value = "true"
        }
        env {
          name  = "SOL_ENABLE_CURATED_GIT_PUSH"
          value = tostring(var.enable_curated_git_push)
        }
        env {
          name  = "SOL_GITHUB_REPO"
          value = var.github_repo
        }
        env {
          name  = "SOL_EXCITON_GITHUB_REPO"
          value = var.exciton_github_repo
        }
        env {
          name  = "SOL_GITHUB_BRANCH"
          value = var.github_branch
        }
        env {
          name  = "SOL_GITHUB_TOKEN_SECRET"
          value = google_secret_manager_secret.github_pat.secret_id
        }
      }
    }
  }

  depends_on = [google_project_service.apis["run.googleapis.com"]]
}

# -----------------------------------------------------------------------------
# 8. Cloud Workflows Dispatcher + Cloud Tasks FIFO Queues + Cloud Scheduler
# -----------------------------------------------------------------------------
resource "google_workflows_workflow" "dispatcher" {
  name                = "sol-dispatcher"
  region              = var.region
  description         = "Dispatches SOL Engine & Exciton-MoA suites to Cloud Run Jobs (<4h) or Spot Batch VMs (>=4h) with GCS mutex locking"
  service_account     = google_service_account.scheduler.id
  deletion_protection = false
  labels              = var.labels
  source_contents     = file("${path.module}/../workflows/sol_dispatcher.yaml")

  user_env_vars = {
    SOL_REGION                  = var.region
    SOL_VERTEX_LOCATION         = var.vertex_location
    SOL_LLM_MODEL               = var.vertex_model
    SOL_GCS_STATE_BUCKET        = google_storage_bucket.state.name
    SOL_GCS_ARTIFACT_BUCKET     = google_storage_bucket.artifacts.name
    SOL_BQ_DATASET              = google_bigquery_dataset.telemetry.dataset_id
    SOL_RUNNER_SA_EMAIL         = google_service_account.runner.email
    SOL_CORE_IMAGE              = local.core_image_uri
    SOL_EXCITON_IMAGE           = local.exciton_image_uri
    SOL_ENABLE_CURATED_GIT_PUSH = tostring(var.enable_curated_git_push)
    SOL_GITHUB_REPO             = var.github_repo
    SOL_EXCITON_GITHUB_REPO     = var.exciton_github_repo
    SOL_GITHUB_BRANCH           = var.github_branch
    SOL_GITHUB_TOKEN_SECRET     = google_secret_manager_secret.github_pat.secret_id
  }

  depends_on = [
    google_project_service.apis["workflows.googleapis.com"],
    google_project_service.apis["workflowexecutions.googleapis.com"],
  ]
}

resource "google_cloud_tasks_queue" "domain_queues" {
  for_each = local.queues
  name     = each.key
  location = var.region

  rate_limits {
    max_concurrent_dispatches = 1
    max_dispatches_per_second = 0.05
  }

  retry_config {
    max_attempts       = 5
    min_backoff        = "30s"
    max_backoff        = "600s"
    max_doublings      = 4
  }

  depends_on = [google_project_service.apis["cloudtasks.googleapis.com"]]
}

resource "google_cloud_scheduler_job" "suites" {
  for_each         = var.enable_schedules ? local.schedules : {}
  name             = each.key
  description      = "Scheduled trigger for ${each.key} -> Cloud Tasks ${each.value.queue} -> sol-dispatcher"
  schedule         = each.value.cron
  time_zone        = var.schedule_timezone
  region           = var.region
  attempt_deadline = "180s"

  http_target {
    http_method = "POST"
    uri         = "https://cloudtasks.googleapis.com/v2/projects/${var.project_id}/locations/${var.region}/queues/${google_cloud_tasks_queue.domain_queues[each.value.queue].name}/tasks"

    headers = {
      "Content-Type" = "application/json"
    }

    body = base64encode(jsonencode({
      task = {
        httpRequest = {
          httpMethod = "POST"
          url        = "https://workflowexecutions.googleapis.com/v1/projects/${var.project_id}/locations/${var.region}/workflows/${google_workflows_workflow.dispatcher.name}/executions"
          headers = {
            "Content-Type" = "application/json"
          }
          body = base64encode(jsonencode({
            argument = jsonencode(each.value.input)
          }))
          oauthToken = {
            serviceAccountEmail = google_service_account.scheduler.email
            scope               = "https://www.googleapis.com/auth/cloud-platform"
          }
        }
      }
    }))

    oauth_token {
      service_account_email = google_service_account.scheduler.email
      scope                 = "https://www.googleapis.com/auth/cloud-platform"
    }
  }

  depends_on = [
    google_project_service.apis["cloudscheduler.googleapis.com"],
    google_service_account_iam_member.scheduler_act_as_self,
  ]
}

# -----------------------------------------------------------------------------
# 9. Optional Keyless GitHub Actions Workload Identity Federation (Mobile Dispatch)
# -----------------------------------------------------------------------------
resource "google_iam_workload_identity_pool" "github" {
  count                     = var.enable_github_wif ? 1 : 0
  workload_identity_pool_id = "sol-github-pool"
  display_name              = "SOL GitHub Actions Pool"
  description               = "Keyless OIDC federation for TechmanStudios GitHub Actions dispatch"
  depends_on                = [google_project_service.apis["iam.googleapis.com"]]
}

resource "google_iam_workload_identity_pool_provider" "github" {
  count                              = var.enable_github_wif ? 1 : 0
  workload_identity_pool_id          = google_iam_workload_identity_pool.github[0].workload_identity_pool_id
  workload_identity_pool_provider_id = "sol-github-oidc"
  display_name                       = "GitHub OIDC Provider"

  attribute_mapping = {
    "google.subject"             = "assertion.sub"
    "attribute.actor"            = "assertion.actor"
    "attribute.repository"       = "assertion.repository"
    "attribute.repository_owner" = "assertion.repository_owner"
  }

  attribute_condition = "assertion.repository_owner == '${var.github_org}' && assertion.repository == '${var.github_repo}'"

  oidc {
    issuer_uri = "https://token.actions.githubusercontent.com"
  }
}

resource "google_service_account_iam_member" "github_wif_scheduler_impersonation" {
  count              = var.enable_github_wif ? 1 : 0
  service_account_id = google_service_account.scheduler.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github[0].name}/attribute.repository/${var.github_repo}"
}

# -----------------------------------------------------------------------------
# 10. Optional Monthly Billing Budget Guardrails (50%, 90%, 100%)
# -----------------------------------------------------------------------------
resource "google_billing_budget" "sol_monthly" {
  count           = var.billing_account_id != "" ? 1 : 0
  billing_account = var.billing_account_id
  display_name    = "SOL Engine Monthly Budget (${var.project_id})"

  budget_filter {
    projects = ["projects/${data.google_project.current.number}"]
  }

  amount {
    specified_amount {
      currency_code = "USD"
      units         = tostring(floor(var.monthly_budget_usd))
    }
  }

  threshold_rules {
    threshold_percent = 0.5
  }
  threshold_rules {
    threshold_percent = 0.9
  }
  threshold_rules {
    threshold_percent = 1.0
  }

  depends_on = [google_project_service.apis["billingbudgets.googleapis.com"]]
}
