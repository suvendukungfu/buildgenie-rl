TASK_HARD = {
    "id": "hard",
    "title": "AstraStream: Billion-Scale Event Log",
    "objective": "Build a global event processing system capable of 1M+ concurrent user ingestion and <2s p99 ingestion latency.",
    "description": "Peak innovation required. Use of distributed messaging and partitioned data stores is expected.",
    "budget": 250000,
    "time": 45,
    "constraints": {
        "concurrency": 1000000,
        "throughput_events_per_sec": 500000,
        "latency_target_sec": 2.0,
        "budget_limit": 250000
    },
    "grading": {
        "correctness": 0.35,
        "risk_management": 0.35,
        "cost_efficiency": 0.2,
        "scalability": 0.1
    }
}
