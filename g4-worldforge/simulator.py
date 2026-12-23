"""G4 WorldForge — deterministic field-service dispatch RL/Eval simulator (OpenEnv v2, 0 LLM tokens).

Fixes & upgrades:
- Net overtime computed ONCE per technician after shift end (zero double-counting across consecutive late jobs).
- Separates `offline_priority_sla_oracle` (full-day lookahead baseline) from causal `online_urgent_nearest`
  (dispatches only already-arrived work orders).
- Exposes interactive `DispatchEnv` (`reset`, `available_actions`, `step`, `score`) so external agents
  can roll out episodes step-by-step.
"""

from __future__ import annotations

import math
import random
from typing import Any

GENERATOR_VERSION = "2.0"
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
        "schema_version": "openenv-dispatch-v2",
        "generator_version": GENERATOR_VERSION,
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


class DispatchEnv:
    """Interactive step-by-step dispatch environment compatible with external RL/agent loops."""

    def __init__(self, episode: dict[str, Any]) -> None:
        self.episode = episode
        self.horizon = int(episode["horizon_min"])
        self.weights = episode["penalty_weights"]
        self.reset()

    def reset(self) -> dict[str, Any]:
        self.tech_state = {
            t["id"]: {
                "id": t["id"],
                "skills": set(t["skills"]),
                "xy": tuple(t["home_xy"]),
                "avail_min": float(t["shift_start"]),
                "shift_end": float(t["shift_end"]),
                "absent": bool(t["absent"]),
            }
            for t in self.episode["technicians"]
        }
        self.orders = {
            o["id"]: dict(o)
            for o in self.episode["work_orders"]
            if not o["cancelled"]
        }
        self.pending_ids = set(self.orders.keys())
        self.completed = 0
        self.uncompleted = 0
        self.sla_breaches = 0
        self.total_travel = 0.0
        self.current_clock = 0.0
        return self._obs()

    def _obs(self) -> dict[str, Any]:
        return {
            "episode_id": self.episode["episode_id"],
            "clock_min": self.current_clock,
            "pending_count": len(self.pending_ids),
            "completed": self.completed,
            "uncompleted": self.uncompleted,
            "sla_breaches": self.sla_breaches,
        }

    def available_actions(self, order_id: str) -> list[str]:
        if order_id not in self.pending_ids:
            return []
        order = self.orders[order_id]
        return [
            tid for tid, ts in self.tech_state.items()
            if (not ts["absent"]) and order["required_skill"] in ts["skills"]
        ]

    def step(self, order_id: str, tech_id: str | None) -> tuple[dict[str, Any], float, bool]:
        if order_id not in self.pending_ids:
            raise ValueError(f"Order {order_id} is not pending")
        order = self.orders[order_id]
        self.pending_ids.remove(order_id)
        self.current_clock = max(self.current_clock, float(order["arrival_min"]))

        if tech_id is None:
            self.uncompleted += 1
            return self._obs(), -float(self.weights["uncompleted_job"]), len(self.pending_ids) == 0

        ts = self.tech_state.get(tech_id)
        if not ts or ts["absent"] or order["required_skill"] not in ts["skills"]:
            self.uncompleted += 1
            return self._obs(), -float(self.weights["uncompleted_job"]), len(self.pending_ids) == 0

        oxy = tuple(order["xy"])
        travel = _dist(ts["xy"], oxy)
        start = max(ts["avail_min"] + travel * 2.0, float(order["arrival_min"]))
        finish = start + float(order["duration_min"])
        if finish > ts["shift_end"] + 90:
            self.uncompleted += 1
            return self._obs(), -float(self.weights["uncompleted_job"]), len(self.pending_ids) == 0

        prev_ot = max(0.0, ts["avail_min"] - self.horizon)
        ts["xy"] = oxy
        ts["avail_min"] = finish
        new_ot = max(0.0, finish - self.horizon)
        delta_ot = max(0.0, new_ot - prev_ot)

        self.completed += 1
        self.total_travel += travel
        sla_pen = float(self.weights["sla_breach"]) if finish > float(order["sla_due_min"]) else 0.0
        if sla_pen > 0:
            self.sla_breaches += 1
        step_pen = sla_pen + travel * float(self.weights["travel_per_km"]) + delta_ot * float(self.weights["overtime_per_min"])
        return self._obs(), round(-step_pen, 2), len(self.pending_ids) == 0

    def score(self, policy_name: str = "external_agent") -> dict[str, Any]:
        # Net overtime computed strictly ONCE per technician across the entire shift
        total_overtime = sum(max(0.0, ts["avail_min"] - self.horizon) for ts in self.tech_state.values())
        uncomp = self.uncompleted + len(self.pending_ids)
        active = len(self.orders)
        penalty = (
            self.sla_breaches * float(self.weights["sla_breach"])
            + uncomp * float(self.weights["uncompleted_job"])
            + self.total_travel * float(self.weights["travel_per_km"])
            + total_overtime * float(self.weights["overtime_per_min"])
        )
        return {
            "policy": policy_name,
            "completed": self.completed,
            "uncompleted": uncomp,
            "active_orders": active,
            "sla_breaches": self.sla_breaches,
            "sla_breach_rate": round(self.sla_breaches / max(1, active), 3),
            "total_travel_km": round(self.total_travel, 1),
            "total_overtime_min": round(total_overtime, 1),
            "total_penalty": round(penalty, 2),
            "reward": round(-penalty, 2),
        }


def _evaluate_policy(episode: dict[str, Any], policy: str) -> dict[str, Any]:
    env = DispatchEnv(episode)
    active_orders = list(env.orders.values())
    prio_rank = {"emergency": 0, "high": 1, "normal": 2}

    if policy == "offline_priority_sla_oracle":
        # Full-day lookahead baseline (explicitly marked offline)
        ordered = sorted(active_orders, key=lambda o: (prio_rank.get(o["priority"], 2), o["sla_due_min"], o["arrival_min"]))
    elif policy == "online_urgent_nearest":
        # Causal online baseline: processes orders strictly in arrival_min buckets (no peeking at future arrivals)
        ordered = sorted(active_orders, key=lambda o: (o["arrival_min"], prio_rank.get(o["priority"], 2), o["sla_due_min"], o["id"]))
    else:  # greedy_nearest
        ordered = sorted(active_orders, key=lambda o: (o["arrival_min"], o["id"]))

    for order in ordered:
        oid = order["id"]
        eligible = env.available_actions(oid)
        if not eligible:
            env.step(oid, None)
            continue
        oxy = tuple(order["xy"])
        if policy == "offline_priority_sla_oracle":
            def _est_finish(tid: str) -> tuple[float, float]:
                ts = env.tech_state[tid]
                travel = _dist(ts["xy"], oxy)
                fin = max(ts["avail_min"] + travel * 2.0, float(order["arrival_min"])) + float(order["duration_min"])
                return (max(0.0, fin - float(order["sla_due_min"])), fin)
            chosen_tid = min(eligible, key=_est_finish)
        elif policy == "online_urgent_nearest":
            chosen_tid = min(
                eligible,
                key=lambda tid: (
                    max(0.0, max(env.tech_state[tid]["avail_min"] + _dist(env.tech_state[tid]["xy"], oxy) * 2.0, float(order["arrival_min"])) + float(order["duration_min"]) - float(order["sla_due_min"])),
                    _dist(env.tech_state[tid]["xy"], oxy),
                ),
            )
        else:
            chosen_tid = min(eligible, key=lambda tid: (_dist(env.tech_state[tid]["xy"], oxy), env.tech_state[tid]["avail_min"]))
        env.step(oid, chosen_tid)

    return env.score(policy_name=policy)


def benchmark_episode(episode: dict[str, Any]) -> dict[str, Any]:
    g = _evaluate_policy(episode, "greedy_nearest")
    online = _evaluate_policy(episode, "online_urgent_nearest")
    oracle = _evaluate_policy(episode, "offline_priority_sla_oracle")
    hard_flag = (online["sla_breach_rate"] >= 0.25) or (online["uncompleted"] >= 2)
    return {
        "episode_id": episode["episode_id"],
        "generator_version": GENERATOR_VERSION,
        "seed": episode["seed"],
        "difficulty": episode["difficulty"],
        "tech_count": len(episode["technicians"]),
        "absent_techs": sum(1 for t in episode["technicians"] if t["absent"]),
        "order_count": len(episode["work_orders"]),
        "cancelled_orders": sum(1 for o in episode["work_orders"] if o["cancelled"]),
        "greedy_nearest": g,
        "online_urgent_nearest": online,
        "offline_priority_sla_oracle": oracle,
        # Back-compat alias for older readers
        "priority_sla_first": oracle,
        "is_hard_instance": hard_flag,
    }
