from .common import TaskSpec


TASK_EASY = TaskSpec(
    task_id="easy",
    difficulty="easy",
    title="MVP: Collaborative Todo System",
    objective="Ship a collaborative todo app for small teams without over-engineering the MVP.",
    project_description=(
        "Build a lean SaaS collaboration product with authentication, low-latency shared edits, "
        "and enough reliability for a paid beta launch."
    ),
    success_criteria=[
        "Launch a credible MVP inside a tight budget.",
        "Keep collaboration responsive for small teams.",
        "Preserve scope discipline and avoid enterprise-only complexity.",
    ],
    mandatory_features=["oauth", "real-time sync", "offline mode"],
    recommended_stack=["fastapi", "postgres", "react", "websocket"],
    required_architecture=[
        "managed postgres",
        "single-region app tier",
        "websocket collaboration gateway",
    ],
    required_roadmap=[
        "beta launch in two weeks",
        "analytics and observability before GA",
        "post-launch sync hardening",
    ],
    optimization_focus=["query indexing", "asset caching", "connection pooling"],
    innovation_keywords=["offline-first", "presence", "conflict resolution"],
    anti_patterns=[
        "microservices",
        "kafka",
        "kubernetes",
        "multi-region active-active",
        "blockchain",
    ],
    boardroom_priority=["cost control", "scope discipline", "shipping velocity"],
    risk_hotspots=["scope creep", "sync conflicts", "auth regressions"],
    budget_limit=15_000,
    time_limit_days=20,
    target_users=1_000,
    latency_target_seconds=0.5,
    availability_target=0.99,
    simplicity_bias=0.9,
)
