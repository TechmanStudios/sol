variable "project_id" {
  description = "Target Google Cloud Project ID for hosting the SOL Engine."
  type        = string

  validation {
    condition     = length(trimspace(var.project_id)) > 0
    error_message = "project_id must be a non-empty GCP Project ID."
  }
}

variable "region" {
  description = "Primary Google Cloud region for Cloud Run, Cloud Batch, Workflows, Cloud Tasks, and Artifact Registry."
  type        = string
  default     = "us-central1"
}

variable "vertex_location" {
  description = "Vertex AI endpoint location ('global' recommended for Gemini 2.5 / 3 preview availability and dynamic routing)."
  type        = string
  default     = "global"
}

variable "vertex_model" {
  description = "Optional Vertex AI Gemini model ID override (`SOL_LLM_MODEL`, e.g. 'google/gemini-2.5-flash' or 'gemini-3.5-flash'). Leave empty to use tools/sol-llm/models.json defaults."
  type        = string
  default     = ""
}

variable "image_tag" {
  description = "Container image tag in Artifact Registry deployed to Cloud Run Services and Jobs."
  type        = string
  default     = "latest"
}

variable "enable_direct_iap" {
  description = "Enable Direct Cloud Run Identity-Aware Proxy (IAP). Requires a Google Cloud Organization. Set false on standalone projects to fall back to IAM-authenticated Cloud Run (`roles/run.invoker` + `gcloud run services proxy`)."
  type        = bool
  default     = true
}

variable "iap_allowed_members" {
  description = "IAM principals granted access to the live SOL Telemetry Dashboard (`roles/iap.httpsResourceAccessor` when enable_direct_iap=true, or `roles/run.invoker` when enable_direct_iap=false). Example: ['domain:techmanstudios.com'] or ['user:founder@gmail.com']."
  type        = list(string)
  default     = []
}

variable "enable_curated_git_push" {
  description = "Allow cloud jobs to commit curated markdown/JSON summaries (<2 MiB allowlist) back to GitHub using Secret Manager PAT `sol-github-pat`."
  type        = bool
  default     = true
}

variable "github_org" {
  description = "GitHub organization or owner name used for optional Workload Identity Federation condition scoping."
  type        = string
  default     = "TechmanStudios"
}

variable "github_repo" {
  description = "Primary SOL Engine GitHub repository (`owner/repo`)."
  type        = string
  default     = "TechmanStudios/sol"
}

variable "exciton_github_repo" {
  description = "Frontier_OS / Exciton-MoA submodule GitHub repository (`owner/repo`)."
  type        = string
  default     = "TechmanStudios/Frontier_OS"
}

variable "github_branch" {
  description = "Target Git branch for curated cloud writebacks."
  type        = string
  default     = "main"
}

variable "enable_github_wif" {
  description = "Provision keyless GitHub Actions Workload Identity Pool + OIDC Provider so GitHub Mobile / Issue labels can dispatch GCP runs without static JSON keys."
  type        = bool
  default     = true
}

variable "enable_schedules" {
  description = "Enable automated Cloud Scheduler cron triggers for SOL Core, RSI, Self-Train, and Exciton-MoA suites."
  type        = bool
  default     = true
}

variable "schedule_timezone" {
  description = "IANA timezone for Cloud Scheduler cron jobs."
  type        = string
  default     = "Etc/UTC"
}

variable "spot_machine_type" {
  description = "Default GCE machine type used by Cloud Batch Spot VM bursts (>=4h sweeps, overnight self-train, Sovereign Burn-In)."
  type        = string
  default     = "n2d-highcpu-4"
}

variable "billing_account_id" {
  description = "Optional Billing Account ID (e.g. '012345-6789AB-CDEF01') to attach automated 50%/90%/100% Cloud Billing budget alerts. Leave empty to skip."
  type        = string
  default     = ""
}

variable "monthly_budget_usd" {
  description = "Monthly USD spend alert target when billing_account_id is provided."
  type        = number
  default     = 25
}

variable "labels" {
  description = "Common resource labels applied across GCP resources."
  type        = map(string)
  default = {
    app        = "sol-engine"
    managed_by = "terraform"
  }
}
