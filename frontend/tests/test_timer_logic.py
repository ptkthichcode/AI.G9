from core.schedule_logic import finish_timer_session, timer_controls


def _state(status="running", mode="daily_budget", remaining=537):
    return {
        "status": status,
        "mode": mode,
        "total_seconds": 900,
        "remaining_seconds": remaining,
        "credited_seconds": 0,
        "daily_budget_seconds": 900,
        "pomodoro_seconds": 1500,
    }


def test_finish_timer_credits_whole_minutes_and_resets():
    schedule = [{"status": "active", "plan_minutes": 20, "studied_minutes": 0}]
    result = finish_timer_session(_state(remaining=270), schedule)
    assert schedule[0]["studied_minutes"] == 10
    assert result["status"] == "idle"
    assert result["total_seconds"] == 900
    assert result["end_ts"] is None


def test_finish_timer_paused_and_idle():
    schedule = [{"status": "active", "plan_minutes": 20, "studied_minutes": 0}]
    paused = finish_timer_session(_state("paused", remaining=600), schedule)
    assert schedule[0]["studied_minutes"] == 5
    idle = {"status": "idle", "total_seconds": 1500, "remaining_seconds": 1500}
    assert finish_timer_session(idle, schedule) == idle


def test_finish_timer_overflow_becomes_free_study_and_switches_mode():
    schedule = [{"status": "completed", "plan_minutes": 5, "studied_minutes": 5, "checkout_verified": True}]
    result = finish_timer_session(_state(remaining=0), schedule)
    assert result["free_study_minutes"] == 15
    assert result["mode"] == "pomodoro"
    assert result["total_seconds"] == 1500


def test_timer_controls_keep_stop_and_reset_available():
    controls = timer_controls({"status": "running"}, [{"status": "completed"}], frozen=True)
    assert controls["can_pause"] is True
    assert controls["can_reset"] is True
    assert controls["can_start"] is False
    assert timer_controls({"status": "idle"}, [{"status": "completed"}], False)["can_start"] is True
