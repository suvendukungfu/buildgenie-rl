TASK_MEDIUM = {
    "id": "medium",
    "title": "SafetySync: Rapid Response Alerting",
    "objective": "Build a real-time accident detection and high-velocity alerting system with GPS accuracy.",
    "description": "Multi-regional traffic monitoring with <100ms latency for notification dispatch.",
    "budget": 45000,
    "time": 30,
    "constraints": {
        "gps_precision_meters": 5,
        "latency_target_ms": 100,
        "high_uptime_required": 0.999,
        "concurrent_alerts": 50000
    },
    "grading": {
        "risk_management": 0.4,
        "scalability": 0.3,
        "cost_efficiency": 0.3
    }
}
