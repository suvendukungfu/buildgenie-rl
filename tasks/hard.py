from .common import TaskSpec


TASK_HARD = TaskSpec(
    task_id="hard",
    difficulty="hard",
    title="AstraStream: Billion-Scale Event Log",
    objective="Design a global event ingestion platform for million-user bursts and sub-2s p99 processing.",
    project_description=(
        "This workload needs distributed ingestion, partitioned storage, and multi-region resilience. "
        "Naive single-node designs will collapse under the traffic envelope."
    ),
    success_criteria=[
        "Sustain high-throughput stream ingestion without hotspots.",
        "Preserve low p99 latency under burst traffic.",
        "Recover gracefully from regional failures and backpressure events.",
    ],
    mandatory_features=["stream ingestion", "partitioned event log", "multi-region failover"],
    recommended_stack=["kafka", "redis", "clickhouse", "object storage"],
    required_architecture=[
        "partitioned kafka",
        "consumer groups",
        "sharded storage",
        "multi-region failover",
    ],
    required_roadmap=[
        "ingestion MVP",
        "partition rebalancing rollout",
        "chaos and disaster recovery drills",
    ],
    optimization_focus=["autoscaling", "hot partition detection", "tiered storage"],
    innovation_keywords=[
        "distributed",
        "kafka",
        "sharding",
        "failover",
        "load balancing",
        "stream processing",
    ],
    anti_patterns=[
        "sqlite",
        "single node",
        "single region",
        "batch-only ingestion",
        "rest-only ingestion",
    ],
    boardroom_priority=["scalability", "resilience", "unit economics"],
    risk_hotspots=["hot partitions", "regional outages", "lag accumulation"],
    budget_limit=250_000,
    time_limit_days=45,
    target_users=1_000_000,
    latency_target_seconds=2.0,
    availability_target=0.9995,
    simplicity_bias=0.25,
)
