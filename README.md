# Metro Last-Mile Logistics Simulation
### Multi-Agent AI Simulation | Indian Metro Cities | Python + Groq LLM

![Python](https://img.shields.io/badge/Python-3.10-blue) ![Groq](https://img.shields.io/badge/LLM-Groq%20Llama%203-orange) ![Status](https://img.shields.io/badge/Status-Complete-green)

---

## Problem Statement

How do major Indian metro city last-mile logistics networks respond to a **simultaneous Diwali demand spike and highway blockage**? Which agents experience the most strain, and what decisions lead to better fulfillment outcomes?

---

## What This Project Does

This project simulates a real-world logistics disruption scenario using **5 autonomous AI agents**, each representing a different role in a metro city supply chain. Each agent independently makes decisions over 4 simulation rounds, optimising for their own KPI, while sharing context with other agents — mimicking how real logistics teams communicate under pressure.

---

## Scenario

| Parameter | Detail |
|---|---|
| Cities | Mumbai (Kurla hub), Delhi (Dwarka), Bengaluru (Whitefield) |
| Disruption 1 | Diwali sale — 3x normal order volume (150 orders/day) |
| Disruption 2 | NH-48 highway blockage — +45 min delay per trip |
| Fuel | 8% price surge during simulation period |
| Rounds | 4 simulation rounds |

---

## Agents

| Agent | Role | KPI Measured |
|---|---|---|
| Warehouse Manager | Mumbai Kurla hub | Fulfillment rate |
| Truck Driver | Delhi routes (NH-48 affected) | Deliveries completed |
| Last-Mile Executive | Bengaluru Whitefield 2-wheeler | On-time rate |
| Cost Controller | Network-wide cost analyst | Cost per delivery (₹) |
| Customer Service | Experience & complaints manager | Complaint rate |

---

## Key Findings

| Agent | Avg KPI | Primary Blocker |
|---|---|---|
| Warehouse Manager | Fulfillment rate: 77.5% | NH-48 disruption + fuel surge |
| Truck Driver Delhi | 32.6 deliveries/round | NH-48 blockage |
| Last-Mile Executive | On-time rate: 60.5% | Rerouting delays |
| Cost Controller | ₹184.3 per delivery | Rising fuel + rerouting cost |
| Customer Service | 8.1 complaints/round | Delivery delays from blockage |

> **Key insight:** All 5 agents independently identified NH-48 blockage as the primary bottleneck — validating the simulation's internal consistency. On-time delivery rate dropped to 60.5% (vs ~95% normal) and cost per delivery rose ~37% under dual disruption.

---

## Simulation Output

![Simulation Results](simulation_results.png)

---

## Tech Stack

- **Python 3** — simulation logic and agent orchestration
- **Groq API** (Llama 3.1 8b Instant) — LLM powering autonomous agent decisions
- **Pandas** — data collection and KPI aggregation
- **Matplotlib** — KPI trend charts and findings visualisation
- **Google Colab** — cloud execution (no local compute needed)

---

## How to Run

1. Open [Google Colab](https://colab.research.google.com) and create a new notebook
2. Get a free API key at [console.groq.com](https://console.groq.com)
3. In Cell 1, run:
```python
!pip install groq pandas matplotlib --quiet
```
4. Paste `simulation.py` into Cell 2
5. Replace `YOUR_GROQ_API_KEY_HERE` with your Groq key
6. Run all cells — results and chart generate automatically

---

## Author

**Aniket Borkar**
MMS — Operations Management | Lala Lajpatrai Institute of Management
[aniketborkar2802@gmail.com](mailto:aniketborkar2802@gmail.com)

