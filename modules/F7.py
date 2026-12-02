"""Compatibility entry point; new callers should import modules.schedule_search."""
from .schedule_search import (
    DEFAULT_WEIGHTS, render_weekly_grid, score_schedule,
    search_best_schedules, validate_search_request,
)

__all__ = [
    'DEFAULT_WEIGHTS', 'render_weekly_grid', 'score_schedule',
    'search_best_schedules', 'validate_search_request',
]

if __name__ == '__main__':
    from main import f7_demo
    f7_demo()
