from .common import TaskSpec
from .easy import TASK_EASY
from .hard import TASK_HARD
from .medium import TASK_MEDIUM
from .sovereign import TASK_SOVEREIGN
from .strategic import TASK_STRATEGIC

TASKS: dict[str, TaskSpec] = {
    task.task_id: task
    for task in (
        TASK_EASY,
        TASK_MEDIUM,
        TASK_HARD,
        TASK_STRATEGIC,
        TASK_SOVEREIGN,
    )
}
