from .common import TaskSpec


TASK_MEDIUM = TaskSpec(
    task_id="medium",
    difficulty="medium",
    title="SafetySync: Rapid Response Alerting",
    objective="Operate a real-time accident detection and emergency alerting system with tight latency targets.",
    project_description=(
        "Dispatch urgent alerts from regional traffic feeds with strong uptime, location fidelity, "
        "and operator visibility while staying inside a mid-market budget."
    ),
    success_criteria=[
        "Deliver alerts within 100ms at regional peak load.",
        "Keep routing and notification reliability high during incidents.",
        "Balance resilience with cost-sensitive infrastructure choices.",
    ],
    mandatory_features=["gps precision", "real-time alerting", "operator dashboard"],
    recommended_stack=["fastapi", "postgres", "redis", "pubsub"],
    required_architecture=[
        "regional event queue",
        "geospatial indexing",
        "push notification worker",
    ],
    required_roadmap=[
        "regional pilot",
        "dispatcher escalation workflows",
        "incident analytics and audit trail",
    ],
    optimization_focus=["rate limiting", "retry queues", "on-call drills"],
    innovation_keywords=["geo-aware routing", "idempotent dispatch", "regional failover"],
    anti_patterns=[
        "batch-only processing",
        "manual dispatch",
        "single point of failure",
        "no retry strategy",
    ],
    boardroom_priority=["reliability", "response time", "operational clarity"],
    risk_hotspots=["false positives", "alert storms", "notification backlog"],
    budget_limit=45_000,
    time_limit_days=30,
    target_users=50_000,
    latency_target_seconds=0.1,
    availability_target=0.999,
    simplicity_bias=0.55,
)
