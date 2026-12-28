"""Persistent shared live/offline idle accounting. All times are Unix seconds."""
import math

import rpg_config as cfg
from economy_pricing import ACTIVE_CREDIT_SCALE

WINDOW = 24 * 3600
GRACE = 2 * 3600
PAID_LIMIT = 8 * 3600
CORE_LIMIT = 5
CREDIT_SCALE = 0.20 * ACTIVE_CREDIT_SCALE


def initial_state(start=0.0, used=0.0, cores=0, credits=0):
    return {"window_start": max(0.0, float(start)), "paid_seconds": min(PAID_LIMIT, max(0.0, float(used))),
            "grace_seconds": 0.0, "credits_used": max(0.0, float(credits)),
            "cores_used": min(CORE_LIMIT, max(0, int(cores))), "core_fraction": 0.0,
            "credit_fraction": 0.0, "accounted_until": 0.0, "credit_cap": 0.0}


def restore_state(raw, fallback):
    if not isinstance(raw, dict):
        return fallback
    result = dict(fallback)
    for key in result:
        try:
            value = float(raw.get(key, result[key]))
            if math.isfinite(value) and value >= 0:
                result[key] = value
        except (ValueError, TypeError, OverflowError):
            pass
    result["paid_seconds"] = min(PAID_LIMIT, result["paid_seconds"])
    result["grace_seconds"] = min(GRACE, result["grace_seconds"])
    result["cores_used"] = min(CORE_LIMIT, int(result["cores_used"]))
    return result


def migrate_state(start, used, cores, credits, pending):
    def number(value):
        try:
            value = float(value)
            return max(0.0, value) if math.isfinite(value) else 0.0
        except (ValueError, TypeError, OverflowError):
            return 0.0
    pending = pending if isinstance(pending, dict) else {}
    return initial_state(number(start), number(used) + number(pending.get("capped_s", 0)),
                         number(cores) + number(pending.get("cores", 0)),
                         number(credits) + number(pending.get("credits", 0)))


def _taper_between(start, end):
    return cfg.idle_tapered_seconds(end) - cfg.idle_tapered_seconds(start)


def advance(state, start, end, nominal, power=1.0, idle_pct=0.0, credit_pct=0.0,
            cap_nominal=None, *, credit_rate_multiplier=1.0):
    """Consume an interval once. Caller persists state together with its payout.

    Windows are anchored to the first idle interval. Grace is cumulative across
    restarts and windows, and is reset only by starting active gameplay.
    """
    credits = cores = 0
    start, end = max(0.0, float(start)), max(0.0, float(end))
    start = max(start, state["accounted_until"])
    if not math.isfinite(start) or not math.isfinite(end) or end <= start:
        return credits, cores
    nominal, power = max(0.0, float(nominal)), max(0.0, float(power))
    cap_nominal = nominal if cap_nominal is None else max(0.0, float(cap_nominal))
    while start < end:
        anchor = state["window_start"]
        if not anchor:
            anchor = start
            state["window_start"] = anchor
        if start >= anchor + WINDOW:
            anchor += int((start - anchor) // WINDOW) * WINDOW
            state.update(window_start=anchor, paid_seconds=0.0, credits_used=0.0,
                         cores_used=0, core_fraction=0.0, credit_fraction=0.0, credit_cap=0.0)
        if start < anchor:
            start = min(end, anchor)
            continue
        stop = min(end, anchor + WINDOW)
        duration = stop - start
        state["credit_cap"] = int(cfg.idle_report_cap_credits(cap_nominal, credit_pct, power) * CREDIT_SCALE)
        grace = min(duration, max(0.0, GRACE - state["grace_seconds"]))
        state["grace_seconds"] += grace
        paid = (min(duration - grace, max(0.0, PAID_LIMIT - state["paid_seconds"]))
                if nominal > 0 else 0.0)
        if paid > 0:
            before = state["paid_seconds"]
            state["paid_seconds"] += paid
            tapered = _taper_between(before, before + paid)
            raw = (nominal * cfg.IDLE_KPS * power * (1 + max(0.0, idle_pct))
                   * cfg.BAL_CREDITS * cfg.BAL_IDLE_CREDITS * tapered * CREDIT_SCALE
                   * max(0., float(credit_rate_multiplier)))
            cap = state["credit_cap"]
            available = max(0, cap - int(state["credits_used"]))
            accrued = min(raw + state["credit_fraction"], available)
            gain = int(accrued + 1e-9)
            state["credit_fraction"] = max(0.0, accrued - gain) if gain < available else 0.0
            state["credits_used"] += gain
            credits += gain
            core_raw = state["core_fraction"] + paid * cfg.IDLE_KPS * power / cfg.IDLE_CORE_KILLS
            core_gain = min(max(0, CORE_LIMIT - int(state["cores_used"])), int(core_raw + 1e-9))
            state["cores_used"] += core_gain
            state["core_fraction"] = max(0.0, core_raw - core_gain) if state["cores_used"] < CORE_LIMIT else 0.0
            cores += core_gain
        start = stop
    state["accounted_until"] = max(state["accounted_until"], end)
    return credits, cores
