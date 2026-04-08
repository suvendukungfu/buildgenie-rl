from .common import TaskSpec


TASK_SOVEREIGN = TaskSpec(
    task_id="sovereign",
    difficulty="hard",
    title="Sovereignty: Global Data Compliance Expansion",
    objective="Expand into regulated regions while preserving strict data residency guarantees.",
    project_description=(
        "The platform is entering the EU and APAC under strict residency and access controls. "
        "You need regional isolation, localized encryption, and auditable compliance operations."
    ),
    success_criteria=[
        "Keep regulated data inside approved jurisdictions.",
        "Protect PII with regional encryption and tightly scoped access.",
        "Maintain a unified customer experience without illegal data movement.",
    ],
    mandatory_features=[
        "regional data residency",
        "localized encryption",
        "compliance auditing",
    ],
    recommended_stack=["regional postgres", "kms", "service mesh", "object storage"],
    required_architecture=[
        "shard by region",
        "sovereign cloud accounts",
        "pii tokenization",
        "policy enforcement",
    ],
    required_roadmap=[
        "regional carve-out",
        "data migration rehearsals",
        "compliance certification",
        "incident response readiness",
    ],
    optimization_focus=["regional routing", "key rotation", "audit reporting"],
    innovation_keywords=[
        "data sovereignty",
        "geo-fencing",
        "regional sharding",
        "localized kms",
        "compliance automation",
    ],
    anti_patterns=[
        "global shared database",
        "cross-border pii replication",
        "single-region auth",
        "unencrypted backups",
    ],
    boardroom_priority=["compliance", "trust", "latency"],
    risk_hotspots=["residency violations", "access control drift", "audit evidence gaps"],
    budget_limit=120_000,
    time_limit_days=22,
    target_users=5_000_000,
    latency_target_seconds=0.1,
    availability_target=0.999,
    simplicity_bias=0.4,
)
