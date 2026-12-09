output "dashboard_url" {
  description = "Live HTTPS URL for the SOL Engine Telemetry Dashboard (`sol-dashboard`)."
  value       = google_cloud_run_v2_service.dashboard.uri
}

output "dashboard_access_mode" {
  description = "Configured authentication mode for `sol-dashboard`."
  value       = var.enable_direct_iap ? "direct_iap" : "iam_invoker_proxy"
}

output "artifact_registry_uri" {
  description = "Artifact Registry repository URI hosting SOL container images."
  value       = local.ar_base_uri
}

output "state_bucket" {
  description = "Versioned GCS bucket storing atomic domain state archives and locks."
  value       = google_storage_bucket.state.name
}

output "artifact_bucket" {
  description = "Lifecycle-tiered GCS bucket storing raw `.tar.zst` experiment bundles."
  value       = google_storage_bucket.artifacts.name
}

output "bigquery_dataset" {
  description = "BigQuery dataset ID containing partitioned SOL & Exciton telemetry tables."
  value       = google_bigquery_dataset.telemetry.dataset_id
}

output "dispatcher_workflow_name" {
  description = "Cloud Workflows dispatcher name."
  value       = google_workflows_workflow.dispatcher.name
}

output "scheduler_service_account_email" {
  description = "Service account email used by Cloud Scheduler, Cloud Tasks, Workflows, and GitHub OIDC WIF."
  value       = google_service_account.scheduler.email
}

output "runner_service_account_email" {
  description = "Service account email attached to Cloud Run Jobs and Spot Batch VMs."
  value       = google_service_account.runner.email
}

output "github_wif_provider" {
  description = "Full Workload Identity Provider resource name for GitHub Actions `GCP_WIF_PROVIDER` repository variable."
  value       = var.enable_github_wif ? google_iam_workload_identity_pool_provider.github[0].name : ""
}
