"""
SOL Telemetry System — OpenTelemetry Wrapper
===========================================
Defines the telemetry interfaces, tracer, metrics provider, direct-to-dashboard
exporters, and Google Cloud OTLP (`https://telemetry.googleapis.com`) exporters.
If the opentelemetry library is not installed, it transparently falls back to mock tracers/meters.
"""
from __future__ import annotations

import json
import logging
import os
import urllib.request
from contextlib import contextmanager
from typing import Any, Callable

logger = logging.getLogger("sol.telemetry")

# Global variables
_TRACER = None
_METER = None
_IS_INITIALIZED = False

# NOTE: Unlike earlier local-only defaults, headless sweeps skip localhost HTTP posts
# unless SOL_TELEMETRY_ENDPOINT is explicitly set or an in-process sink is registered.
_DASHBOARD_ENDPOINT = os.getenv("SOL_TELEMETRY_ENDPOINT", "").strip()
_TELEMETRY_ENABLED = os.getenv("SOL_TELEMETRY_ENABLED", "true").lower() == "true"
_GCP_OTLP_DEFAULT_BASE = "https://telemetry.googleapis.com"

_LOCAL_SPAN_SINK: Callable[[list[dict[str, Any]]], None] | None = None
_LOCAL_METRIC_SINK: Callable[[list[dict[str, Any]]], None] | None = None

try:
    from opentelemetry import metrics, trace
    from opentelemetry.sdk.metrics import MeterProvider
    from opentelemetry.sdk.metrics.export import (
        MetricExporter,
        MetricExportResult,
        PeriodicExportingMetricReader,
    )
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import (
        BatchSpanProcessor,
        SimpleSpanProcessor,
        SpanExporter,
        SpanExportResult,
    )

    HAS_OPENTELEMETRY = True
except ImportError:
    HAS_OPENTELEMETRY = False


def register_local_sink(
    span_sink: Callable[[list[dict[str, Any]]], None] | None = None,
    metric_sink: Callable[[list[dict[str, Any]]], None] | None = None,
) -> None:
    """Register in-process callbacks for standalone dashboard streaming without HTTP loopback."""
    global _LOCAL_SPAN_SINK, _LOCAL_METRIC_SINK
    _LOCAL_SPAN_SINK = span_sink
    _LOCAL_METRIC_SINK = metric_sink


def clear_local_sink() -> None:
    """Clear registered in-process telemetry callbacks."""
    register_local_sink(None, None)


def build_gcp_adc_session() -> tuple[Any, dict[str, str]]:
    """Build a `requests.Session` with auto-refreshing Google ADC bearer auth for OTLP."""
    import google.auth
    import google.auth.transport.requests
    import requests
    from requests.auth import AuthBase

    creds, detected_project = google.auth.default(
        scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )
    auth_req = google.auth.transport.requests.Request()
    if not creds.valid or getattr(creds, "expired", False) or not creds.token:
        creds.refresh(auth_req)

    project_id = (
        os.environ.get("GOOGLE_CLOUD_PROJECT", "").strip()
        or os.environ.get("GCP_PROJECT", "").strip()
        or (detected_project or "")
    )

    class _AdcBearerAuth(AuthBase):
        def __call__(self, r):
            if not creds.valid or getattr(creds, "expired", False) or not creds.token:
                creds.refresh(auth_req)
            r.headers["Authorization"] = f"Bearer {creds.token}"
            if project_id:
                r.headers["x-goog-user-project"] = project_id
            return r

    session = requests.Session()
    session.auth = _AdcBearerAuth()
    headers: dict[str, str] = {}
    if project_id:
        headers["x-goog-user-project"] = project_id
    return session, headers


# ---- Fallback Mock Implementations ----


class DummySpan:
    def __init__(self, name="dummy"):
        self.name = name

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass

    def set_attribute(self, key, value):
        return self

    def set_attributes(self, attributes):
        return self

    def record_exception(self, exception):
        return self

    def set_status(self, status, description=""):
        return self


class DummyTracer:
    def start_as_current_span(self, name, *args, **kwargs):
        return DummySpan(name)


class DummyCounter:
    def add(self, amount, attributes=None):
        pass


class DummyGauge:
    def set(self, value, attributes=None):
        pass


class DummyUpDownCounter:
    def add(self, amount, attributes=None):
        pass


class DummyMeter:
    def create_counter(self, name, unit="", description=""):
        return DummyCounter()

    def create_gauge(self, name, unit="", description=""):
        return DummyGauge()

    def create_up_down_counter(self, name, unit="", description=""):
        return DummyUpDownCounter()


# ---- Exporters (Only defined if OpenTelemetry is present) ----

if HAS_OPENTELEMETRY:

    class DirectHttpSpanExporter(SpanExporter):
        def __init__(self, endpoint: str | None = None):
            self.endpoint = (
                endpoint
                if endpoint is not None
                else os.getenv("SOL_TELEMETRY_ENDPOINT", "").strip()
            )

        def export(self, spans):
            if not _TELEMETRY_ENABLED:
                return SpanExportResult.SUCCESS
            if not self.endpoint and _LOCAL_SPAN_SINK is None:
                return SpanExportResult.SUCCESS

            payload = []
            for span in spans:
                parent_id = (
                    format(span.parent.span_id, "016x") if span.parent else None
                )
                span_data = {
                    "name": span.name,
                    "context": {
                        "trace_id": format(span.context.trace_id, "032x"),
                        "span_id": format(span.context.span_id, "016x"),
                    },
                    "parent_id": parent_id,
                    "start_time": span.start_time / 1e9 if span.start_time else None,
                    "end_time": span.end_time / 1e9 if span.end_time else None,
                    "attributes": dict(span.attributes) if span.attributes else {},
                    "status": {
                        "status_code": (
                            span.status.status_code.name
                            if span.status.status_code
                            else "UNSET"
                        ),
                        "description": span.status.description or "",
                    },
                }
                payload.append(span_data)

            if not payload:
                return SpanExportResult.SUCCESS

            if _LOCAL_SPAN_SINK is not None:
                try:
                    _LOCAL_SPAN_SINK(payload)
                except Exception:
                    pass

            if self.endpoint:
                try:
                    req = urllib.request.Request(
                        self.endpoint,
                        data=json.dumps({"spans": payload}).encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    with urllib.request.urlopen(req, timeout=1.0):
                        pass
                except Exception:
                    pass
            return SpanExportResult.SUCCESS

        def shutdown(self) -> None:
            pass


    class DirectHttpMetricExporter(MetricExporter):
        def __init__(self, endpoint: str | None = None):
            super().__init__()
            self.endpoint = (
                endpoint
                if endpoint is not None
                else os.getenv("SOL_TELEMETRY_ENDPOINT", "").strip()
            )

        def export(
            self, metrics_data, timeout_millis=1000, **kwargs
        ) -> MetricExportResult:
            if not _TELEMETRY_ENABLED:
                return MetricExportResult.SUCCESS
            if not self.endpoint and _LOCAL_METRIC_SINK is None:
                return MetricExportResult.SUCCESS

            payload = []
            for resource_metric in metrics_data.resource_metrics:
                for scope_metric in resource_metric.scope_metrics:
                    for metric in scope_metric.metrics:
                        metric_data = {
                            "name": metric.name,
                            "description": metric.description or "",
                            "unit": metric.unit or "",
                            "data_points": [],
                        }
                        try:
                            for point in metric.data.data_points:
                                point_data = {
                                    "attributes": (
                                        dict(point.attributes)
                                        if point.attributes
                                        else {}
                                    ),
                                    "start_time_unix_nano": point.start_time_unix_nano,
                                    "time_unix_nano": point.time_unix_nano,
                                    "value": point.value,
                                }
                                metric_data["data_points"].append(point_data)
                        except Exception:
                            pass
                        payload.append(metric_data)

            if not payload:
                return MetricExportResult.SUCCESS

            if _LOCAL_METRIC_SINK is not None:
                try:
                    _LOCAL_METRIC_SINK(payload)
                except Exception:
                    pass

            if self.endpoint:
                try:
                    req = urllib.request.Request(
                        self.endpoint,
                        data=json.dumps({"metrics": payload}).encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    with urllib.request.urlopen(req, timeout=1.0):
                        pass
                except Exception:
                    pass
            return MetricExportResult.SUCCESS

        def shutdown(self, timeout_millis=3000, **kwargs) -> None:
            pass

        def force_flush(self, timeout_millis=10000, **kwargs) -> bool:
            return True


# ---- API Implementation ----


def reset_telemetry_for_testing() -> None:
    """Reset module telemetry state so tests can re-initialize cleanly."""
    global _TRACER, _METER, _IS_INITIALIZED, _TELEMETRY_ENABLED, _DASHBOARD_ENDPOINT
    _TRACER = None
    _METER = None
    _IS_INITIALIZED = False
    _TELEMETRY_ENABLED = os.getenv("SOL_TELEMETRY_ENABLED", "true").lower() == "true"
    _DASHBOARD_ENDPOINT = os.getenv("SOL_TELEMETRY_ENDPOINT", "").strip()


def init_telemetry(service_name: str = "sol-system"):
    """
    Initializes the OpenTelemetry providers and processors.
    Can be safely called multiple times.
    """
    global _TRACER, _METER, _IS_INITIALIZED, _TELEMETRY_ENABLED, _DASHBOARD_ENDPOINT

    if _IS_INITIALIZED:
        return

    _TELEMETRY_ENABLED = os.getenv("SOL_TELEMETRY_ENABLED", "true").lower() == "true"
    _DASHBOARD_ENDPOINT = os.getenv("SOL_TELEMETRY_ENDPOINT", "").strip()

    if not _TELEMETRY_ENABLED:
        logger.info("SOL Telemetry is disabled via env variable.")
        _TRACER = DummyTracer()
        _METER = DummyMeter()
        _IS_INITIALIZED = True
        return

    if not HAS_OPENTELEMETRY:
        logger.warning(
            "opentelemetry libraries not found. Falling back to mock telemetry."
        )
        _TRACER = DummyTracer()
        _METER = DummyMeter()
        _IS_INITIALIZED = True
        return

    try:
        project_id = (
            os.getenv("GOOGLE_CLOUD_PROJECT", "").strip()
            or os.getenv("GCP_PROJECT", "").strip()
        )
        resource_attrs: dict[str, Any] = {"service.name": service_name}
        if project_id:
            resource_attrs["gcp.project_id"] = project_id
        resource = Resource.create(resource_attrs)

        trace_provider = TracerProvider(resource=resource)
        metric_readers = []

        # Attach dashboard exporter only when SOL_TELEMETRY_ENDPOINT or in-process sink is active
        if _DASHBOARD_ENDPOINT or _LOCAL_SPAN_SINK is not None:
            direct_span_exporter = DirectHttpSpanExporter(_DASHBOARD_ENDPOINT)
            if _LOCAL_SPAN_SINK is not None and not _DASHBOARD_ENDPOINT:
                trace_provider.add_span_processor(
                    SimpleSpanProcessor(direct_span_exporter)
                )
            else:
                trace_provider.add_span_processor(
                    BatchSpanProcessor(
                        direct_span_exporter, schedule_delay_millis=250
                    )
                )

        if _DASHBOARD_ENDPOINT or _LOCAL_METRIC_SINK is not None:
            direct_metric_exporter = DirectHttpMetricExporter(_DASHBOARD_ENDPOINT)
            metric_readers.append(
                PeriodicExportingMetricReader(
                    direct_metric_exporter, export_interval_millis=1000
                )
            )

        # Google Cloud OTLP (`SOL_GCP_TELEMETRY=true`) or explicit OTLP endpoint
        gcp_telemetry = os.getenv("SOL_GCP_TELEMETRY", "").lower() in {
            "1",
            "true",
            "yes",
        }
        otlp_base = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "").strip()
        if gcp_telemetry and not otlp_base:
            otlp_base = _GCP_OTLP_DEFAULT_BASE

        otlp_trace_endpoint = (
            os.getenv("OTEL_EXPORTER_OTLP_TRACES_ENDPOINT", "").strip()
            or (f"{otlp_base.rstrip('/')}/v1/traces" if otlp_base else "")
        )
        otlp_metric_endpoint = (
            os.getenv("OTEL_EXPORTER_OTLP_METRICS_ENDPOINT", "").strip()
            or (f"{otlp_base.rstrip('/')}/v1/metrics" if otlp_base else "")
        )

        adc_session = None
        adc_headers: dict[str, str] | None = None
        if gcp_telemetry:
            try:
                adc_session, adc_headers = build_gcp_adc_session()
            except Exception as auth_exc:
                logger.warning(
                    "SOL_GCP_TELEMETRY enabled, but ADC initialization failed (%s); skipping GCP OTLP.",
                    auth_exc,
                )
                otlp_trace_endpoint = ""
                otlp_metric_endpoint = ""

        if otlp_trace_endpoint:
            try:
                from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
                    OTLPSpanExporter,
                )

                otlp_exporter = OTLPSpanExporter(
                    endpoint=otlp_trace_endpoint,
                    headers=adc_headers,
                    session=adc_session,
                )
                trace_provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
            except ImportError:
                pass

        if otlp_metric_endpoint:
            try:
                from opentelemetry.exporter.otlp.proto.http.metric_exporter import (
                    OTLPMetricExporter,
                )

                otlp_m_exporter = OTLPMetricExporter(
                    endpoint=otlp_metric_endpoint,
                    headers=adc_headers,
                    session=adc_session,
                )
                metric_readers.append(PeriodicExportingMetricReader(otlp_m_exporter))
            except ImportError:
                pass

        trace.set_tracer_provider(trace_provider)
        _TRACER = trace.get_tracer(service_name)

        meter_provider = MeterProvider(
            resource=resource, metric_readers=metric_readers
        )
        metrics.set_meter_provider(meter_provider)
        _METER = metrics.get_meter(service_name)

        _IS_INITIALIZED = True
        logger.info(
            "SOL OpenTelemetry initialized successfully for service: %s (dashboard=%s, gcp_otlp=%s)",
            service_name,
            bool(_DASHBOARD_ENDPOINT or _LOCAL_SPAN_SINK is not None),
            gcp_telemetry,
        )
    except Exception as e:
        logger.error("Error initializing OpenTelemetry: %s. Falling back to mock.", e)
        _TRACER = DummyTracer()
        _METER = DummyMeter()
        _IS_INITIALIZED = True


def get_tracer(service_name: str = "sol-system") -> DummyTracer | trace.Tracer:
    """Returns the initialized tracer instance."""
    global _TRACER
    if _TRACER is None:
        init_telemetry(service_name)
    return _TRACER


def get_meter(service_name: str = "sol-system") -> DummyMeter | metrics.Meter:
    """Returns the initialized meter instance."""
    global _METER
    if _METER is None:
        init_telemetry(service_name)
    return _METER


@contextmanager
def trace_span(
    name: str, attributes: dict | None = None, service_name: str = "sol-system"
):
    """Convenient context manager for starting a span."""
    tracer = get_tracer(service_name)
    with tracer.start_as_current_span(name) as span:
        if attributes:
            for k, v in attributes.items():
                span.set_attribute(k, v)
        yield span
