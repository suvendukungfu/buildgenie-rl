from .common import TaskSpec


TASK_STRATEGIC = TaskSpec(
    task_id="strategic",
    difficulty="hard",
    title="Strategy: Post-Quantum Security Migration",
    objective="Migrate a global financial ledger to post-quantum cryptography without downtime.",
    project_description=(
        "You are defending a regulated, high-value ledger from store-now-decrypt-later attackers. "
        "The migration must preserve latency, auditability, and governance controls."
    ),
    success_criteria=[
        "Inventory and replace vulnerable cryptography safely.",
        "Deliver a dual-stack migration path with rollback safety.",
        "Maintain regulator-grade auditability and key management.",
    ],
    mandatory_features=["kyber", "dilithium", "hsm", "crypto inventory"],
    recommended_stack=["hsm", "service mesh", "postgres", "audit ledger"],
    required_architecture=[
        "dual-stack crypto",
        "canary migration",
        "hardware-backed key management",
        "multi-signature governance",
    ],
    required_roadmap=[
        "inventory existing cryptography",
        "dual-run pilot",
        "ledger cutover",
        "deprecation plan",
    ],
    optimization_focus=["latency benchmarking", "rollback drills", "tamper-evident audit"],
    innovation_keywords=[
        "post-quantum",
        "kyber",
        "dilithium",
        "hsm",
        "zero-downtime",
        "dual-stack",
    ],
    anti_patterns=[
        "big-bang migration",
        "shared root keys",
        "manual rotation",
        "planned downtime",
    ],
    boardroom_priority=["security", "auditability", "continuity"],
    risk_hotspots=["compatibility gaps", "key ceremony errors", "regulatory findings"],
    budget_limit=200_000,
    time_limit_days=25,
    target_users=10_000_000,
    latency_target_seconds=0.02,
    availability_target=0.99999,
    simplicity_bias=0.35,
)
