"""G4 WorldForge — deterministic field-service dispatch RL/Eval simulator (OpenEnv-compatible, 0 LLM tokens)."""

from __future__ import annotations

import math
import random
from typing import Any

SKILLS = ("hvac", "electrical", "plumbing", "fiber")


def _dist(a: tuple[float, float], b: tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def generate_episode(seed: int, n_techs: int = 12, n_orders: int = 36, difficulty: str = "hard") -> dict[str, Any]:
    rng = random.Random(seed)
    horizon_min = 480  # 8-hour shift
    techs: list[dict[str, Any]] = []
    for i in range(n_techs):
        k = rng.randint(1, 2) if difficulty == "hard" else rng.randint(2, 3)
        skills = sorted(rng.sample(SKILLS, k))
        absent = difficulty == "hard" and rng.random() < 0.12
        techs.append({
            "id": f"T-{i+1:02d}",
            "skills": skills,
            "home_xy": [round(rng.uniform(0, 20), 1), round(rng.uniform(0, 20), 1)],
            "shift_start": 0,
            "shift_end": horizon_min,
            "absent": absent,
        })

    orders: list[dict[str, Any]] = []
    for j in range(n_orders):
        req_skill = rng.choice(SKILLS)
        is_emergency = rng.random() < (0.28 if difficulty == "hard" else 0.1)
        cancelled = rng.random() < (0.08 if difficulty == "hard" else 0.03)
        arrival = rng.randint(0, 260) if is_emergency else 0
        dur = rng.randint(35, 95) if difficulty == "hard" else rng.randint(30, 60)
        slack = rng.randint(45, 130) if is_emergency else rng.randint(90, 380)
        sla_due = min(horizon_min + 60, arrival + dur + slack)
        orders.append({
            "id": f"WO-{j+1:03d}",
            "required_skill": req_skill,
            "xy": [round(rng.uniform(0, 20), 1), round(rng.uniform(0, 20), 1)],
            "arrival_min": arrival,
            "duration_min": dur,
            "sla_due_min": sla_due,
            "priority": "emergency" if is_emergency else rng.choice(["high", "normal", "normal"]),
            "cancelled": cancelled,
        })

    return {
        "schema_version": "openenv-dispatch-v1",
        "episode_id": f"wf-dispatch-{difficulty}-{seed}",
        "seed": seed,
        "difficulty": difficulty,
        "horizon_min": horizon_min,
        "technicians": techs,
        "work_orders": orders,
        "penalty_weights": {
            "sla_breach": 25.0,
            "uncompleted_job": 80.0,
            "travel_per_km": 1.2,
            "overtime_per_min": 0.8,
        },
    }


def _evaluate_policy(episode: dict[str, Any], policy: str) -> dict[str, Any]:
    weights = episode["penalty_weights"]
    horizon = episode["horizon_min"]
    tech_state = [
        {"id": t["id"], "skills": set(t["skills"]), "xy": tuple(t["home_xy"]), "avail_min": t["shift_start"], "shift_end": t["shift_end"], "absent": t["absent"]}
        for t in episode["technicians"]
    ]
    active_orders = [o for o in episode["work_orders"] if not o["cancelled"]]

    if policy == "priority_sla_first":
        prio_rank = {"emergency": 0, "high": 1, "normal": 2}
        ordered = sorted(active_orders, key=lambda o: (prio_rank.get(o["priority"], 2), o["sla_due_min"], o["arrival_min"]))
    else:  # greedy_nearest
        ordered = sorted(active_orders, key=lambda o: (o["arrival_min"], o["id"]))

    completed = 0
    uncompleted = 0
    sla_breaches = 0
    total_travel = 0.0
    total_overtime = 0.0

    for order in ordered:
        oxy = tuple(order["xy"])
        eligible = [ts for ts in tech_state if (not ts["absent"]) and order["required_skill"] in ts["skills"]]
        if not eligible:
            uncompleted += 1
            continue

        if policy == "greedy_nearest":
            chosen = min(eligible, key=lambda ts: (_dist(ts["xy"], oxy), ts["avail_min"]))
        else:
            def _est_finish(ts: dict[str, Any]) -> tuple[float, float]:
                travel = _dist(ts["xy"], oxy)
                start = max(ts["avail_min"] + travel * 2.0, order["arrival_min"])
                fin = start + order["duration_min"]
                return (max(0.0, fin - order["sla_due_min"]), fin)
            chosen = min(eligible, key=_est_finish)

        travel = _dist(chosen["xy"], oxy)
        start = max(chosen["avail_min"] + travel * 2.0, order["arrival_min"])
        finish = start + order["duration_min"]

        if finish > chosen["shift_end"] + 90:
            uncompleted += 1
            continue

        chosen["xy"] = oxy
        chosen["avail_min"] = finish
        completed += 1
        total_travel += travel
        if finish > order["sla_due_min"]:
            sla_breaches += 1
        if finish > horizon:
            total_overtime += finish - horizon

    penalty = (
        sla_breaches * weights["sla_breach"]
        + uncompleted * weights["uncompleted_job"]
        + total_travel * weights["travel_per_km"]
        + total_overtime * weights["overtime_per_min"]
    )
    return {
        "policy": policy,
        "completed": completed,
        "uncompleted": uncompleted,
        "active_orders": len(active_orders),
        "sla_breaches": sla_breaches,
        "sla_breach_rate": round(sla_breaches / max(1, len(active_orders)), 3),
        "total_travel_km": round(total_travel, 1),
        "total_overtime_min": round(total_overtime, 1),
        "total_penalty": round(penalty, 2),
        "reward": round(-penalty, 2),
    }


def benchmark_episode(episode: dict[str, Any]) -> dict[str, Any]:
    g = _evaluate_policy(episode, "greedy_nearest")
    p = _evaluate_policy(episode, "priority_sla_first")
    hard_flag = (p["sla_breach_rate"] >= 0.25) or (p["uncompleted"] >= 2)
    return {
        "episode_id": episode["episode_id"],
        "seed": episode["seed"],
        "difficulty": episode["difficulty"],
        "tech_count": len(episode["technicians"]),
        "absent_techs": sum(1 for t in episode["technicians"] if t["absent"]),
        "order_count": len(episode["work_orders"]),
        "cancelled_orders": sum(1 for o in episode["work_orders"] if o["cancelled"]),
        "greedy_nearest": g,
        "priority_sla_first": p,
        "is_hard_instance": hard_flag,
    }
