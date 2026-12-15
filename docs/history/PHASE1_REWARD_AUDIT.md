# Phase 1C — Reward Function Forensic Audit

## Executive Summary

**Conclusion: The manuscript Eq. 3 is INCOMPLETE. It omits several terms present in the implementation. The corrected equation must include all 7 reward components.**

---

## 1. Source Files Inspected

| File | Purpose |
|------|---------|
| `ppo/reward_engine.py` | **Authoritative implementation** of reward calculation |
| `ppo/pipeline_env.py` | Environment that calls reward engine, shows pre/post metrics |
| `ppo/action_mapper.py` | Action space definition |

---

## 2. Code Formula (from `reward_engine.py`)

```python
def calculate_reward(self, action_str: str, success: bool, pre_metrics: dict, post_metrics: dict) -> float:
    reward = 0.0

    if action_str == "Ignore Event":
        # If we correctly ignored a low severity event
        if pre_metrics.get("severity_score", 0) < 30.0:
            reward += 20.0                    # [TERM 1] Correct ignore reward
        # If we ignored a critical fault or drift, heavily penalize
        elif pre_metrics.get("consumer_health", 0) == 1 or pre_metrics.get("severity_score", 0) > 70.0:
            reward -= 100.0                   # [TERM 2] Ignore + crash/high severity penalty
    else:
        # Active recovery taken
        if success:
            reward += 100.0                   # [TERM 3] Action success reward

            # Bonus for improved throughput
            if post_metrics.get("throughput", 0) > pre_metrics.get("throughput", 0):
                reward += 30.0                # [TERM 4] Throughput bonus (+30)

            # Maintained Uptime (implied by success)
            reward += 20.0                    # [TERM 5] Uptime/maintenance reward
        else:
            reward -= 100.0                   # [TERM 6] Action failure penalty
            reward -= 75.0                    # [TERM 6b] Increased downtime penalty

        # Repeated recovery attempts / unnecessary acting
        if pre_metrics.get("severity_score", 0) < 20.0 and pre_metrics.get("consumer_health", 0) == 0:
            reward -= 25.0                    # [TERM 7] Unnecessary-action penalty (-25)

    # High Latency penalty applies regardless of action
    if post_metrics.get("latency", 0) > 2.0:
        reward -= 50.0                        # [TERM 8] Latency penalty (-50)

    return reward
```

---

## 3. Manuscript Formula (Eq. 3)

From the manuscript (main.tex, lines around Eq. 3):

> The reward function is defined as:
> $$r = \begin{cases}
> +100 & \text{if recovery succeeds} \\
> -100 & \text{if recovery fails} \\
> -25 & \text{if unnecessary action} \\
> -50 & \text{if high latency}
> \end{cases}$$

**Manuscript Eq. 3 includes only 4 terms.**

---

## 4. Term-by-Term Comparison

| # | Term | Code Implementation | Manuscript Eq. 3 | Status |
|---|------|---------------------|------------------|--------|
| 1 | Correct ignore (low severity) | `+20` if `action="Ignore"` AND `severity < 30` | **MISSING** | ❌ Missing |
| 2 | Ignore + crash/high severity penalty | `-100` if `action="Ignore"` AND (`consumer_health=1` OR `severity > 70`) | **MISSING** | ❌ Missing |
| 3 | Action success reward | `+100` if `action≠"Ignore"` AND `success=True` | ✅ Present (`+100`) | ✅ Match |
| 4 | Throughput bonus | `+30` if `success` AND `post_throughput > pre_throughput` | **MISSING** | ❌ Missing |
| 5 | Uptime/maintenance reward | `+20` if `success` | **MISSING** | ❌ Missing |
| 6 | Action failure penalty | `-100` if `action≠"Ignore"` AND `success=False` | ✅ Present (`-100`) | ✅ Match |
| 6b | Downtime penalty | `-75` additional if failure | **MISSING** | ❌ Missing |
| 7 | Unnecessary action penalty | `-25` if `action≠"Ignore"` AND `severity < 20` AND `consumer_health=0` | ✅ Present (`-25`) | ✅ Match |
| 8 | Latency penalty | `-50` if `post_latency > 2.0` (any action) | ✅ Present (`-50`) | ✅ Match |

---

## 5. Missing Terms Summary

**4 terms in manuscript vs 8 terms in code:**

| Missing Term | Code Value | Condition |
|--------------|------------|-----------|
| Correct ignore reward | +20 | Ignore + severity < 30 |
| Ignore critical penalty | -100 | Ignore + (consumer_health=1 OR severity > 70) |
| Throughput bonus | +30 | Success + throughput improved |
| Uptime reward | +20 | Success (any recovery) |
| Downtime penalty (additional) | -75 | Failure (on top of -100) |

---

## 6. Corrected LaTeX Equation

```latex
\begin{equation}
r = \begin{cases}
\textbf{Ignore Event:} \\
\quad +20 & \text{if } \delta < 30 \text{ (correct ignore)} \\
\quad -100 & \text{if } \text{consumer\_health}=1 \lor \delta > 70 \text{ (ignore critical)} \\[6pt]
\textbf{Active Recovery (success):} \\
\quad +100 & \text{base success reward} \\
\quad +30 & \text{if } \text{throughput}_{\text{post}} > \text{throughput}_{\text{pre}} \text{ (throughput bonus)} \\
\quad +20 & \text{uptime maintenance reward} \\[6pt]
\textbf{Active Recovery (failure):} \\
\quad -100 & \text{base failure penalty} \\
\quad -75 & \text{additional downtime penalty} \\[6pt]
\textbf{Unnecessary Action:} \\
\quad -25 & \text{if } \delta < 20 \land \text{consumer\_health}=0 \land \text{action} \neq \text{Ignore} \\[6pt]
\textbf{Latency Penalty (global):} \\
\quad -50 & \text{if } \text{latency}_{\text{post}} > 2.0
\end{cases}
\label{eq:reward_full}
\end{equation}
```

---

## 7. Additional Observations

### 7.1 Reward Shaping Complexity
The implementation uses **pre/post metrics comparison** (throughput improvement), which is a form of reward shaping not mentioned in the manuscript.

### 7.2 "Ignore Event" Special Case
The code treats "Ignore Event" as a distinct action with its own reward logic, not just a "do nothing" baseline. This is significant for PPO training.

### 7.3 Latency Penalty is Global
The -50 latency penalty applies **regardless of action taken** (including Ignore), which the manuscript implies but doesn't state explicitly.

### 7.4 Double Penalty on Failure
Failure incurs -100 (base) + -75 (downtime) = **-175 total**, not just -100.

---

## 8. Classification

| Issue | Classification |
|-------|----------------|
| Manuscript Eq. 3 incomplete | 🟡 CLARIFICATION ONLY (replace with corrected equation) |
| Implementation correctness | ✅ VERIFIED / NO ACTION |
| Reward shaping (throughput bonus) | 🟠 ANALYSIS REQUIRED (document in manuscript) |
| Double failure penalty | 🟠 ANALYSIS REQUIRED (document in manuscript) |
