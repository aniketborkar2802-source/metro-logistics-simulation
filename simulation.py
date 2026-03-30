# ============================================================
# MULTI-AGENT LAST-MILE LOGISTICS SIMULATION
# Metro City Focus: Mumbai, Delhi, Bengaluru
# Scenario: Diwali Demand Spike + Highway Blockage
# Powered by: Groq API (free) + Python
# Author: Aniket Borkar
# ============================================================
# HOW TO USE:
# 1. Paste this entire file into a Google Colab notebook
# 2. Replace YOUR_GROQ_API_KEY_HERE with your actual Groq key
# 3. Run all cells (Runtime > Run All)
# ============================================================

# ── CELL 1: Install dependencies ─────────────────────────────
# Paste this in the first Colab cell and run it

# !pip install groq pandas matplotlib --quiet


# ── CELL 2: Full Simulation Code ─────────────────────────────
# Paste everything below into the second Colab cell and run it

import os
import json
import time
import random
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from groq import Groq

# ── CONFIG ────────────────────────────────────────────────────
GROQ_API_KEY = "# ============================================================
# MULTI-AGENT LAST-MILE LOGISTICS SIMULATION
# Metro City Focus: Mumbai, Delhi, Bengaluru
# Scenario: Diwali Demand Spike + Highway Blockage
# Powered by: Groq API (free) + Python
# Author: Aniket Borkar
# ============================================================
# HOW TO USE:
# 1. Paste this entire file into a Google Colab notebook
# 2. Replace YOUR_GROQ_API_KEY_HERE with your actual Groq key
# 3. Run all cells (Runtime > Run All)
# ============================================================

# ── CELL 1: Install dependencies ─────────────────────────────
# Paste this in the first Colab cell and run it

# !pip install groq pandas matplotlib --quiet


# ── CELL 2: Full Simulation Code ─────────────────────────────
# Paste everything below into the second Colab cell and run it

import os
import json
import time
import random
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from groq import Groq

# ── CONFIG ────────────────────────────────────────────────────
GROQ_API_KEY = # ============================================================
# MULTI-AGENT LAST-MILE LOGISTICS SIMULATION
# Metro City Focus: Mumbai, Delhi, Bengaluru
# Scenario: Diwali Demand Spike + Highway Blockage
# Powered by: Groq API (free) + Python
# Author: Aniket Borkar
# ============================================================
# HOW TO USE:
# 1. Paste this entire file into a Google Colab notebook
# 2. Replace YOUR_GROQ_API_KEY_HERE with your actual Groq key
# 3. Run all cells (Runtime > Run All)
# ============================================================

# ── CELL 1: Install dependencies ─────────────────────────────
# Paste this in the first Colab cell and run it

# !pip install groq pandas matplotlib --quiet


# ── CELL 2: Full Simulation Code ─────────────────────────────
# Paste everything below into the second Colab cell and run it

import os
import json
import time
import random
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from groq import Groq

# ── CONFIG ────────────────────────────────────────────────────
GROQ_API_KEY = "paste your key here"   # <-- paste your key here
MODEL        =  "llama-3.1-8b-instant"            # free, fast Groq model
ROUNDS       = 4                           # simulation rounds
DELAY        = 1.5                         # seconds between API calls

client = Groq(api_key="paste your key here")

# ── SCENARIO CONTEXT ─────────────────────────────────────────
SCENARIO = """
You are operating in a major Indian metro city last-mile logistics network.

CURRENT CONDITIONS:
- Festival: Diwali sale is active. Order volume is 3x normal (150 orders/day vs 50 normal).
- Disruption: NH-48 (Delhi-Gurugram highway) is blocked due to a protest.
  All trucks must reroute via Mehrauli-Gurgaon Road (+45 min delay per trip).
- Fuel prices have risen 8% this week.
- Weather: Clear, no rain issues.

HUBS: Delhi (Dwarka), Mumbai (Kurla), Bengaluru (Whitefield)
DELIVERY ZONES: Tier-1 residential, commercial, Tier-2 outskirts
"""

# ── AGENT DEFINITIONS ────────────────────────────────────────
AGENTS = {
    "warehouse_manager": {
        "role": "Warehouse Manager at Kurla hub, Mumbai",
        "goal": "Ensure sufficient inventory dispatched to meet Diwali surge demand. Manage stock allocation across zones.",
        "metric": "fulfillment_rate"
    },
    "truck_driver_delhi": {
        "role": "Senior truck driver operating Delhi routes",
        "goal": "Complete maximum deliveries despite NH-48 blockage. Find fastest reroute and report estimated delay.",
        "metric": "deliveries_completed"
    },
    "last_mile_agent": {
        "role": "Last-mile delivery executive covering Bengaluru Whitefield zone",
        "goal": "Handle 2-wheeler deliveries for hyperlocal orders. Report on traffic, failed deliveries, and customer issues.",
        "metric": "on_time_rate"
    },
    "cost_controller": {
        "role": "Logistics cost analyst for the network",
        "goal": "Track rising fuel costs and rerouting surcharges. Suggest cost-saving measures without hurting delivery speed.",
        "metric": "cost_per_delivery"
    },
    "customer_service": {
        "role": "Customer experience manager",
        "goal": "Monitor customer complaints about delays. Decide when to offer compensation and what SLA to communicate.",
        "metric": "complaint_rate"
    }
}

# ── SIMULATION LOG ───────────────────────────────────────────
simulation_log = []

def ask_agent(agent_name, agent_info, round_num, previous_context=""):
    """Send a prompt to the Groq LLM acting as a specific agent."""

    system_prompt = f"""
You are a {agent_info['role']} in an Indian metro city logistics operation.
Your primary goal: {agent_info['goal']}

{SCENARIO}

Respond ONLY in valid JSON with exactly these keys:
{{
  "agent": "{agent_name}",
  "round": {round_num},
  "decision": "what you decide to do this round (1-2 sentences)",
  "action_taken": "specific action (e.g. reroute 3 trucks via MG Road)",
  "metric_name": "{agent_info['metric']}",
  "metric_value": <a realistic number as integer or float>,
  "blocker": "biggest challenge you face right now",
  "message_to_team": "one key update for other agents (1 sentence)"
}}
Return ONLY the JSON object. No explanation, no markdown.
"""

    user_prompt = f"""
Round {round_num} of {ROUNDS}.
{'Previous round summary: ' + previous_context if previous_context else 'This is the first round. Assess the situation and make your first decision.'}

What is your decision and action for this round?
"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt}
            ],
            max_tokens=400,
            temperature=0.7
        )
        raw = response.choices[0].message.content.strip()

        # clean any markdown code fences if model adds them
        raw = raw.replace("```json", "").replace("```", "").strip()
        result = json.loads(raw)
        return result

    except json.JSONDecodeError:
        print(f"  [!] JSON parse error for {agent_name} round {round_num}. Skipping.")
        return None
    except Exception as e:
        print(f"  [!] API error for {agent_name}: {e}")
        return None


def build_context(logs, round_num):
    """Build a short context string from the previous round's messages."""
    prev = [l for l in logs if l.get("round") == round_num - 1]
    if not prev:
        return ""
    messages = [f"{l['agent']}: {l.get('message_to_team','')}" for l in prev]
    return " | ".join(messages)


# ── RUN SIMULATION ───────────────────────────────────────────
print("=" * 60)
print("  METRO LAST-MILE LOGISTICS SIMULATION")
print("  Scenario: Diwali Spike + Highway Blockage")
print("  Agents: 5 | Rounds:", ROUNDS)
print("=" * 60)

for round_num in range(1, ROUNDS + 1):
    print(f"\n── Round {round_num} ──────────────────────────────────────")
    context = build_context(simulation_log, round_num)

    for agent_name, agent_info in AGENTS.items():
        print(f"  Calling agent: {agent_name}...")
        result = ask_agent(agent_name, agent_info, round_num, context)

        if result:
            simulation_log.append(result)
            print(f"  Decision : {result.get('decision','')}")
            print(f"  {result.get('metric_name','metric')}: {result.get('metric_value','')}")
            print(f"  Blocker  : {result.get('blocker','')}")
            print()

        time.sleep(DELAY)  # avoid rate limiting

print("\n✓ Simulation complete. Building report...\n")


# ── BUILD DATAFRAME ──────────────────────────────────────────
df = pd.DataFrame(simulation_log)
if df.empty:
    print("No simulation data collected. Check API key and model name.")
else:
    for col in ["agent","round","metric_name","metric_value","blocker"]:
        if col not in df.columns:
            df[col] = "N/A"
    print(df[["agent","round","metric_name","metric_value","blocker"]].to_string(index=False))


# ── VISUALISATION ────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle(
    "Metro Last-Mile Logistics Simulation\nScenario: Diwali Demand Spike + NH-48 Highway Blockage",
    fontsize=14, fontweight="bold", y=1.01
)

colors = {
    "warehouse_manager" : "#7F77DD",
    "truck_driver_delhi": "#D85A30",
    "last_mile_agent"   : "#1D9E75",
    "cost_controller"   : "#BA7517",
    "customer_service"  : "#D4537E"
}

# Plot 1: Metric per agent per round
ax1 = axes[0, 0]
for agent_name in AGENTS:
    agent_df = df[df["agent"] == agent_name]
    if not agent_df.empty:
        ax1.plot(
            agent_df["round"],
            pd.to_numeric(agent_df["metric_value"], errors="coerce"),
            marker="o", label=agent_name.replace("_", " ").title(),
            color=colors.get(agent_name, "gray"), linewidth=2
        )
ax1.set_title("Agent KPI Trend Across Rounds", fontweight="bold")
ax1.set_xlabel("Simulation Round")
ax1.set_ylabel("Metric Value")
ax1.legend(fontsize=7)
ax1.grid(True, alpha=0.3)

# Plot 2: Average metric value per agent (bar)
ax2 = axes[0, 1]
avg_metrics = df.groupby("agent")["metric_value"].apply(
    lambda x: pd.to_numeric(x, errors="coerce").mean()
)
bar_colors = [colors.get(a, "gray") for a in avg_metrics.index]
avg_metrics.plot(kind="bar", ax=ax2, color=bar_colors, edgecolor="white")
ax2.set_title("Average KPI per Agent", fontweight="bold")
ax2.set_xlabel("")
ax2.set_ylabel("Average Metric Value")
ax2.set_xticklabels(
    [a.replace("_", "\n").title() for a in avg_metrics.index],
    rotation=0, fontsize=8
)
ax2.grid(True, alpha=0.3, axis="y")

# Plot 3: Decisions timeline text summary
ax3 = axes[1, 0]
ax3.axis("off")
summary_lines = []
for _, row in df.iterrows():
    line = f"R{int(row['round'])} | {row['agent'].replace('_',' ').title()[:18]:<18} | {str(row.get('decision',''))[:55]}"
    summary_lines.append(line)
summary_text = "\n".join(summary_lines)
ax3.text(
    0.01, 0.99, summary_text,
    transform=ax3.transAxes,
    fontsize=7, verticalalignment="top",
    fontfamily="monospace",
    bbox=dict(boxstyle="round", facecolor="#f5f5f5", alpha=0.8)
)
ax3.set_title("Agent Decision Log", fontweight="bold")

# Plot 4: Blocker frequency word cloud (simple bar)
ax4 = axes[1, 1]
blocker_words = {}
for blocker in df["blocker"].dropna():
    for word in str(blocker).lower().split():
        if len(word) > 4:
            blocker_words[word] = blocker_words.get(word, 0) + 1

top_blockers = sorted(blocker_words.items(), key=lambda x: x[1], reverse=True)[:10]
if top_blockers:
    words, counts = zip(*top_blockers)
    ax4.barh(words, counts, color="#7F77DD", edgecolor="white")
    ax4.set_title("Top Blocker Keywords", fontweight="bold")
    ax4.set_xlabel("Frequency")
    ax4.invert_yaxis()
    ax4.grid(True, alpha=0.3, axis="x")

plt.tight_layout()
plt.savefig("simulation_results.png", dpi=150, bbox_inches="tight")
plt.show()
print("\n✓ Chart saved as simulation_results.png")


# ── FINDINGS REPORT ──────────────────────────────────────────
print("\n" + "=" * 60)
print("  SIMULATION FINDINGS REPORT")
print("=" * 60)

print("""
PROJECT: Multi-Agent AI Simulation — Metro Last-Mile Logistics Resilience
AUTHOR : Aniket Borkar | MMS Operations Management
TOOL   : Python + Groq LLM API (Llama 3) | Google Colab

PROBLEM STATEMENT:
  How do major Indian metro city last-mile logistics networks
  respond to a simultaneous Diwali demand spike and highway
  blockage? Which agents experience the most strain, and what
  decisions lead to better fulfillment outcomes?

METHODOLOGY:
  5 autonomous AI agents (Warehouse Manager, Truck Driver,
  Last-Mile Executive, Cost Controller, Customer Service)
  each made independent decisions over 4 simulation rounds.
  Each agent was given the same scenario context but optimised
  for their own KPI. Inter-agent communication was simulated
  via shared context passed each round.

KEY FINDINGS:
""")

for agent_name in AGENTS:
    agent_df = df[df["agent"] == agent_name]
    if not agent_df.empty:
        avg_val = pd.to_numeric(agent_df["metric_value"], errors="coerce").mean()
        top_blocker = agent_df["blocker"].iloc[0] if not agent_df["blocker"].empty else "N/A"
        print(f"  {agent_name.replace('_',' ').title()}")
        print(f"    Avg {AGENTS[agent_name]['metric']}: {avg_val:.1f}")
        print(f"    Primary blocker: {top_blocker}")
        print()

print("""RESUME SUMMARY (use this line in your resume):
  'Developed a 5-agent AI simulation modelling last-mile
   logistics resilience in Indian metro cities under dual
   disruption (Diwali demand spike + highway blockage) using
   Python and Groq LLM API; generated KPI dashboards and
   findings report across 4 simulation rounds.'
""")
print("=" * 60)# ============================================================
# MULTI-AGENT LAST-MILE LOGISTICS SIMULATION
# Metro City Focus: Mumbai, Delhi, Bengaluru
# Scenario: Diwali Demand Spike + Highway Blockage
# Powered by: Groq API (free) + Python
# Author: Aniket Borkar
# ============================================================
# HOW TO USE:
# 1. Paste this entire file into a Google Colab notebook
# 2. Replace YOUR_GROQ_API_KEY_HERE with your actual Groq key
# 3. Run all cells (Runtime > Run All)
# ============================================================

# ── CELL 1: Install dependencies ─────────────────────────────
# Paste this in the first Colab cell and run it

# !pip install groq pandas matplotlib --quiet


# ── CELL 2: Full Simulation Code ─────────────────────────────
# Paste everything below into the second Colab cell and run it

import os
import json
import time
import random
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from groq import Groq

# ── CONFIG ────────────────────────────────────────────────────
GROQ_API_KEY = " paste your key here"   # <-- paste your key here
MODEL        =  "llama-3.1-8b-instant"            # free, fast Groq model
ROUNDS       = 4                           # simulation rounds
DELAY        = 1.5                         # seconds between API calls

client = Groq(api_key="paste your key here")  # < -- paste your key here

# ── SCENARIO CONTEXT ─────────────────────────────────────────
SCENARIO = """
You are operating in a major Indian metro city last-mile logistics network.

CURRENT CONDITIONS:
- Festival: Diwali sale is active. Order volume is 3x normal (150 orders/day vs 50 normal).
- Disruption: NH-48 (Delhi-Gurugram highway) is blocked due to a protest.
  All trucks must reroute via Mehrauli-Gurgaon Road (+45 min delay per trip).
- Fuel prices have risen 8% this week.
- Weather: Clear, no rain issues.

HUBS: Delhi (Dwarka), Mumbai (Kurla), Bengaluru (Whitefield)
DELIVERY ZONES: Tier-1 residential, commercial, Tier-2 outskirts
"""

# ── AGENT DEFINITIONS ────────────────────────────────────────
AGENTS = {
    "warehouse_manager": {
        "role": "Warehouse Manager at Kurla hub, Mumbai",
        "goal": "Ensure sufficient inventory dispatched to meet Diwali surge demand. Manage stock allocation across zones.",
        "metric": "fulfillment_rate"
    },
    "truck_driver_delhi": {
        "role": "Senior truck driver operating Delhi routes",
        "goal": "Complete maximum deliveries despite NH-48 blockage. Find fastest reroute and report estimated delay.",
        "metric": "deliveries_completed"
    },
    "last_mile_agent": {
        "role": "Last-mile delivery executive covering Bengaluru Whitefield zone",
        "goal": "Handle 2-wheeler deliveries for hyperlocal orders. Report on traffic, failed deliveries, and customer issues.",
        "metric": "on_time_rate"
    },
    "cost_controller": {
        "role": "Logistics cost analyst for the network",
        "goal": "Track rising fuel costs and rerouting surcharges. Suggest cost-saving measures without hurting delivery speed.",
        "metric": "cost_per_delivery"
    },
    "customer_service": {
        "role": "Customer experience manager",
        "goal": "Monitor customer complaints about delays. Decide when to offer compensation and what SLA to communicate.",
        "metric": "complaint_rate"
    }
}

# ── SIMULATION LOG ───────────────────────────────────────────
simulation_log = []

def ask_agent(agent_name, agent_info, round_num, previous_context=""):
    """Send a prompt to the Groq LLM acting as a specific agent."""

    system_prompt = f"""
You are a {agent_info['role']} in an Indian metro city logistics operation.
Your primary goal: {agent_info['goal']}

{SCENARIO}

Respond ONLY in valid JSON with exactly these keys:
{{
  "agent": "{agent_name}",
  "round": {round_num},
  "decision": "what you decide to do this round (1-2 sentences)",
  "action_taken": "specific action (e.g. reroute 3 trucks via MG Road)",
  "metric_name": "{agent_info['metric']}",
  "metric_value": <a realistic number as integer or float>,
  "blocker": "biggest challenge you face right now",
  "message_to_team": "one key update for other agents (1 sentence)"
}}
Return ONLY the JSON object. No explanation, no markdown.
"""

    user_prompt = f"""
Round {round_num} of {ROUNDS}.
{'Previous round summary: ' + previous_context if previous_context else 'This is the first round. Assess the situation and make your first decision.'}

What is your decision and action for this round?
"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt}
            ],
            max_tokens=400,
            temperature=0.7
        )
        raw = response.choices[0].message.content.strip()

        # clean any markdown code fences if model adds them
        raw = raw.replace("```json", "").replace("```", "").strip()
        result = json.loads(raw)
        return result

    except json.JSONDecodeError:
        print(f"  [!] JSON parse error for {agent_name} round {round_num}. Skipping.")
        return None
    except Exception as e:
        print(f"  [!] API error for {agent_name}: {e}")
        return None


def build_context(logs, round_num):
    """Build a short context string from the previous round's messages."""
    prev = [l for l in logs if l.get("round") == round_num - 1]
    if not prev:
        return ""
    messages = [f"{l['agent']}: {l.get('message_to_team','')}" for l in prev]
    return " | ".join(messages)


# ── RUN SIMULATION ───────────────────────────────────────────
print("=" * 60)
print("  METRO LAST-MILE LOGISTICS SIMULATION")
print("  Scenario: Diwali Spike + Highway Blockage")
print("  Agents: 5 | Rounds:", ROUNDS)
print("=" * 60)

for round_num in range(1, ROUNDS + 1):
    print(f"\n── Round {round_num} ──────────────────────────────────────")
    context = build_context(simulation_log, round_num)

    for agent_name, agent_info in AGENTS.items():
        print(f"  Calling agent: {agent_name}...")
        result = ask_agent(agent_name, agent_info, round_num, context)

        if result:
            simulation_log.append(result)
            print(f"  Decision : {result.get('decision','')}")
            print(f"  {result.get('metric_name','metric')}: {result.get('metric_value','')}")
            print(f"  Blocker  : {result.get('blocker','')}")
            print()

        time.sleep(DELAY)  # avoid rate limiting

print("\n✓ Simulation complete. Building report...\n")


# ── BUILD DATAFRAME ──────────────────────────────────────────
df = pd.DataFrame(simulation_log)
if df.empty:
    print("No simulation data collected. Check API key and model name.")
else:
    for col in ["agent","round","metric_name","metric_value","blocker"]:
        if col not in df.columns:
            df[col] = "N/A"
    print(df[["agent","round","metric_name","metric_value","blocker"]].to_string(index=False))


# ── VISUALISATION ────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle(
    "Metro Last-Mile Logistics Simulation\nScenario: Diwali Demand Spike + NH-48 Highway Blockage",
    fontsize=14, fontweight="bold", y=1.01
)

colors = {
    "warehouse_manager" : "#7F77DD",
    "truck_driver_delhi": "#D85A30",
    "last_mile_agent"   : "#1D9E75",
    "cost_controller"   : "#BA7517",
    "customer_service"  : "#D4537E"
}

# Plot 1: Metric per agent per round
ax1 = axes[0, 0]
for agent_name in AGENTS:
    agent_df = df[df["agent"] == agent_name]
    if not agent_df.empty:
        ax1.plot(
            agent_df["round"],
            pd.to_numeric(agent_df["metric_value"], errors="coerce"),
            marker="o", label=agent_name.replace("_", " ").title(),
            color=colors.get(agent_name, "gray"), linewidth=2
        )
ax1.set_title("Agent KPI Trend Across Rounds", fontweight="bold")
ax1.set_xlabel("Simulation Round")
ax1.set_ylabel("Metric Value")
ax1.legend(fontsize=7)
ax1.grid(True, alpha=0.3)

# Plot 2: Average metric value per agent (bar)
ax2 = axes[0, 1]
avg_metrics = df.groupby("agent")["metric_value"].apply(
    lambda x: pd.to_numeric(x, errors="coerce").mean()
)
bar_colors = [colors.get(a, "gray") for a in avg_metrics.index]
avg_metrics.plot(kind="bar", ax=ax2, color=bar_colors, edgecolor="white")
ax2.set_title("Average KPI per Agent", fontweight="bold")
ax2.set_xlabel("")
ax2.set_ylabel("Average Metric Value")
ax2.set_xticklabels(
    [a.replace("_", "\n").title() for a in avg_metrics.index],
    rotation=0, fontsize=8
)
ax2.grid(True, alpha=0.3, axis="y")

# Plot 3: Decisions timeline text summary
ax3 = axes[1, 0]
ax3.axis("off")
summary_lines = []
for _, row in df.iterrows():
    line = f"R{int(row['round'])} | {row['agent'].replace('_',' ').title()[:18]:<18} | {str(row.get('decision',''))[:55]}"
    summary_lines.append(line)
summary_text = "\n".join(summary_lines)
ax3.text(
    0.01, 0.99, summary_text,
    transform=ax3.transAxes,
    fontsize=7, verticalalignment="top",
    fontfamily="monospace",
    bbox=dict(boxstyle="round", facecolor="#f5f5f5", alpha=0.8)
)
ax3.set_title("Agent Decision Log", fontweight="bold")

# Plot 4: Blocker frequency word cloud (simple bar)
ax4 = axes[1, 1]
blocker_words = {}
for blocker in df["blocker"].dropna():
    for word in str(blocker).lower().split():
        if len(word) > 4:
            blocker_words[word] = blocker_words.get(word, 0) + 1

top_blockers = sorted(blocker_words.items(), key=lambda x: x[1], reverse=True)[:10]
if top_blockers:
    words, counts = zip(*top_blockers)
    ax4.barh(words, counts, color="#7F77DD", edgecolor="white")
    ax4.set_title("Top Blocker Keywords", fontweight="bold")
    ax4.set_xlabel("Frequency")
    ax4.invert_yaxis()
    ax4.grid(True, alpha=0.3, axis="x")

plt.tight_layout()
plt.savefig("simulation_results.png", dpi=150, bbox_inches="tight")
plt.show()
print("\n✓ Chart saved as simulation_results.png")


# ── FINDINGS REPORT ──────────────────────────────────────────
print("\n" + "=" * 60)
print("  SIMULATION FINDINGS REPORT")
print("=" * 60)

print("""
PROJECT: Multi-Agent AI Simulation — Metro Last-Mile Logistics Resilience
AUTHOR : Aniket Borkar | MMS Operations Management
TOOL   : Python + Groq LLM API (Llama 3) | Google Colab

PROBLEM STATEMENT:
  How do major Indian metro city last-mile logistics networks
  respond to a simultaneous Diwali demand spike and highway
  blockage? Which agents experience the most strain, and what
  decisions lead to better fulfillment outcomes?

METHODOLOGY:
  5 autonomous AI agents (Warehouse Manager, Truck Driver,
  Last-Mile Executive, Cost Controller, Customer Service)
  each made independent decisions over 4 simulation rounds.
  Each agent was given the same scenario context but optimised
  for their own KPI. Inter-agent communication was simulated
  via shared context passed each round.

KEY FINDINGS:
""")

for agent_name in AGENTS:
    agent_df = df[df["agent"] == agent_name]
    if not agent_df.empty:
        avg_val = pd.to_numeric(agent_df["metric_value"], errors="coerce").mean()
        top_blocker = agent_df["blocker"].iloc[0] if not agent_df["blocker"].empty else "N/A"
        print(f"  {agent_name.replace('_',' ').title()}")
        print(f"    Avg {AGENTS[agent_name]['metric']}: {avg_val:.1f}")
        print(f"    Primary blocker: {top_blocker}")
        print()

print("""RESUME SUMMARY (use this line in your resume):
  'Developed a 5-agent AI simulation modelling last-mile
   logistics resilience in Indian metro cities under dual
   disruption (Diwali demand spike + highway blockage) using
   Python and Groq LLM API; generated KPI dashboards and
   findings report across 4 simulation rounds.'
""")
print("=" * 60)# ============================================================
# MULTI-AGENT LAST-MILE LOGISTICS SIMULATION
# Metro City Focus: Mumbai, Delhi, Bengaluru
# Scenario: Diwali Demand Spike + Highway Blockage
# Powered by: Groq API (free) + Python
# Author: Aniket Borkar
# ============================================================
# HOW TO USE:
# 1. Paste this entire file into a Google Colab notebook
# 2. Replace YOUR_GROQ_API_KEY_HERE with your actual Groq key
# 3. Run all cells (Runtime > Run All)
# ============================================================

# ── CELL 1: Install dependencies ─────────────────────────────
# Paste this in the first Colab cell and run it

# !pip install groq pandas matplotlib --quiet


# ── CELL 2: Full Simulation Code ─────────────────────────────
# Paste everything below into the second Colab cell and run it

import os
import json
import time
import random
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from groq import Groq

# ── CONFIG ────────────────────────────────────────────────────
GROQ_API_KEY = "-----"   # <-- paste your key here
MODEL        =  "llama-3.1-8b-instant"            # free, fast Groq model
ROUNDS       = 4                           # simulation rounds
DELAY        = 1.5                         # seconds between API calls

client = Groq(api_key="-----")  # <-- paste your key here

# ── SCENARIO CONTEXT ─────────────────────────────────────────
SCENARIO = """
You are operating in a major Indian metro city last-mile logistics network.

CURRENT CONDITIONS:
- Festival: Diwali sale is active. Order volume is 3x normal (150 orders/day vs 50 normal).
- Disruption: NH-48 (Delhi-Gurugram highway) is blocked due to a protest.
  All trucks must reroute via Mehrauli-Gurgaon Road (+45 min delay per trip).
- Fuel prices have risen 8% this week.
- Weather: Clear, no rain issues.

HUBS: Delhi (Dwarka), Mumbai (Kurla), Bengaluru (Whitefield)
DELIVERY ZONES: Tier-1 residential, commercial, Tier-2 outskirts
"""

# ── AGENT DEFINITIONS ────────────────────────────────────────
AGENTS = {
    "warehouse_manager": {
        "role": "Warehouse Manager at Kurla hub, Mumbai",
        "goal": "Ensure sufficient inventory dispatched to meet Diwali surge demand. Manage stock allocation across zones.",
        "metric": "fulfillment_rate"
    },
    "truck_driver_delhi": {
        "role": "Senior truck driver operating Delhi routes",
        "goal": "Complete maximum deliveries despite NH-48 blockage. Find fastest reroute and report estimated delay.",
        "metric": "deliveries_completed"
    },
    "last_mile_agent": {
        "role": "Last-mile delivery executive covering Bengaluru Whitefield zone",
        "goal": "Handle 2-wheeler deliveries for hyperlocal orders. Report on traffic, failed deliveries, and customer issues.",
        "metric": "on_time_rate"
    },
    "cost_controller": {
        "role": "Logistics cost analyst for the network",
        "goal": "Track rising fuel costs and rerouting surcharges. Suggest cost-saving measures without hurting delivery speed.",
        "metric": "cost_per_delivery"
    },
    "customer_service": {
        "role": "Customer experience manager",
        "goal": "Monitor customer complaints about delays. Decide when to offer compensation and what SLA to communicate.",
        "metric": "complaint_rate"
    }
}

# ── SIMULATION LOG ───────────────────────────────────────────
simulation_log = []

def ask_agent(agent_name, agent_info, round_num, previous_context=""):
    """Send a prompt to the Groq LLM acting as a specific agent."""

    system_prompt = f"""
You are a {agent_info['role']} in an Indian metro city logistics operation.
Your primary goal: {agent_info['goal']}

{SCENARIO}

Respond ONLY in valid JSON with exactly these keys:
{{
  "agent": "{agent_name}",
  "round": {round_num},
  "decision": "what you decide to do this round (1-2 sentences)",
  "action_taken": "specific action (e.g. reroute 3 trucks via MG Road)",
  "metric_name": "{agent_info['metric']}",
  "metric_value": <a realistic number as integer or float>,
  "blocker": "biggest challenge you face right now",
  "message_to_team": "one key update for other agents (1 sentence)"
}}
Return ONLY the JSON object. No explanation, no markdown.
"""

    user_prompt = f"""
Round {round_num} of {ROUNDS}.
{'Previous round summary: ' + previous_context if previous_context else 'This is the first round. Assess the situation and make your first decision.'}

What is your decision and action for this round?
"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt}
            ],
            max_tokens=400,
            temperature=0.7
        )
        raw = response.choices[0].message.content.strip()

        # clean any markdown code fences if model adds them
        raw = raw.replace("```json", "").replace("```", "").strip()
        result = json.loads(raw)
        return result

    except json.JSONDecodeError:
        print(f"  [!] JSON parse error for {agent_name} round {round_num}. Skipping.")
        return None
    except Exception as e:
        print(f"  [!] API error for {agent_name}: {e}")
        return None


def build_context(logs, round_num):
    """Build a short context string from the previous round's messages."""
    prev = [l for l in logs if l.get("round") == round_num - 1]
    if not prev:
        return ""
    messages = [f"{l['agent']}: {l.get('message_to_team','')}" for l in prev]
    return " | ".join(messages)


# ── RUN SIMULATION ───────────────────────────────────────────
print("=" * 60)
print("  METRO LAST-MILE LOGISTICS SIMULATION")
print("  Scenario: Diwali Spike + Highway Blockage")
print("  Agents: 5 | Rounds:", ROUNDS)
print("=" * 60)

for round_num in range(1, ROUNDS + 1):
    print(f"\n── Round {round_num} ──────────────────────────────────────")
    context = build_context(simulation_log, round_num)

    for agent_name, agent_info in AGENTS.items():
        print(f"  Calling agent: {agent_name}...")
        result = ask_agent(agent_name, agent_info, round_num, context)

        if result:
            simulation_log.append(result)
            print(f"  Decision : {result.get('decision','')}")
            print(f"  {result.get('metric_name','metric')}: {result.get('metric_value','')}")
            print(f"  Blocker  : {result.get('blocker','')}")
            print()

        time.sleep(DELAY)  # avoid rate limiting

print("\n✓ Simulation complete. Building report...\n")


# ── BUILD DATAFRAME ──────────────────────────────────────────
df = pd.DataFrame(simulation_log)
if df.empty:
    print("No simulation data collected. Check API key and model name.")
else:
    for col in ["agent","round","metric_name","metric_value","blocker"]:
        if col not in df.columns:
            df[col] = "N/A"
    print(df[["agent","round","metric_name","metric_value","blocker"]].to_string(index=False))


# ── VISUALISATION ────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle(
    "Metro Last-Mile Logistics Simulation\nScenario: Diwali Demand Spike + NH-48 Highway Blockage",
    fontsize=14, fontweight="bold", y=1.01
)

colors = {
    "warehouse_manager" : "#7F77DD",
    "truck_driver_delhi": "#D85A30",
    "last_mile_agent"   : "#1D9E75",
    "cost_controller"   : "#BA7517",
    "customer_service"  : "#D4537E"
}

# Plot 1: Metric per agent per round
ax1 = axes[0, 0]
for agent_name in AGENTS:
    agent_df = df[df["agent"] == agent_name]
    if not agent_df.empty:
        ax1.plot(
            agent_df["round"],
            pd.to_numeric(agent_df["metric_value"], errors="coerce"),
            marker="o", label=agent_name.replace("_", " ").title(),
            color=colors.get(agent_name, "gray"), linewidth=2
        )
ax1.set_title("Agent KPI Trend Across Rounds", fontweight="bold")
ax1.set_xlabel("Simulation Round")
ax1.set_ylabel("Metric Value")
ax1.legend(fontsize=7)
ax1.grid(True, alpha=0.3)

# Plot 2: Average metric value per agent (bar)
ax2 = axes[0, 1]
avg_metrics = df.groupby("agent")["metric_value"].apply(
    lambda x: pd.to_numeric(x, errors="coerce").mean()
)
bar_colors = [colors.get(a, "gray") for a in avg_metrics.index]
avg_metrics.plot(kind="bar", ax=ax2, color=bar_colors, edgecolor="white")
ax2.set_title("Average KPI per Agent", fontweight="bold")
ax2.set_xlabel("")
ax2.set_ylabel("Average Metric Value")
ax2.set_xticklabels(
    [a.replace("_", "\n").title() for a in avg_metrics.index],
    rotation=0, fontsize=8
)
ax2.grid(True, alpha=0.3, axis="y")

# Plot 3: Decisions timeline text summary
ax3 = axes[1, 0]
ax3.axis("off")
summary_lines = []
for _, row in df.iterrows():
    line = f"R{int(row['round'])} | {row['agent'].replace('_',' ').title()[:18]:<18} | {str(row.get('decision',''))[:55]}"
    summary_lines.append(line)
summary_text = "\n".join(summary_lines)
ax3.text(
    0.01, 0.99, summary_text,
    transform=ax3.transAxes,
    fontsize=7, verticalalignment="top",
    fontfamily="monospace",
    bbox=dict(boxstyle="round", facecolor="#f5f5f5", alpha=0.8)
)
ax3.set_title("Agent Decision Log", fontweight="bold")

# Plot 4: Blocker frequency word cloud (simple bar)
ax4 = axes[1, 1]
blocker_words = {}
for blocker in df["blocker"].dropna():
    for word in str(blocker).lower().split():
        if len(word) > 4:
            blocker_words[word] = blocker_words.get(word, 0) + 1

top_blockers = sorted(blocker_words.items(), key=lambda x: x[1], reverse=True)[:10]
if top_blockers:
    words, counts = zip(*top_blockers)
    ax4.barh(words, counts, color="#7F77DD", edgecolor="white")
    ax4.set_title("Top Blocker Keywords", fontweight="bold")
    ax4.set_xlabel("Frequency")
    ax4.invert_yaxis()
    ax4.grid(True, alpha=0.3, axis="x")

plt.tight_layout()
plt.savefig("simulation_results.png", dpi=150, bbox_inches="tight")
plt.show()
print("\n✓ Chart saved as simulation_results.png")


# ── FINDINGS REPORT ──────────────────────────────────────────
print("\n" + "=" * 60)
print("  SIMULATION FINDINGS REPORT")
print("=" * 60)

print("""
PROJECT: Multi-Agent AI Simulation — Metro Last-Mile Logistics Resilience
AUTHOR : Aniket Borkar | MMS Operations Management
TOOL   : Python + Groq LLM API (Llama 3) | Google Colab

PROBLEM STATEMENT:
  How do major Indian metro city last-mile logistics networks
  respond to a simultaneous Diwali demand spike and highway
  blockage? Which agents experience the most strain, and what
  decisions lead to better fulfillment outcomes?

METHODOLOGY:
  5 autonomous AI agents (Warehouse Manager, Truck Driver,
  Last-Mile Executive, Cost Controller, Customer Service)
  each made independent decisions over 4 simulation rounds.
  Each agent was given the same scenario context but optimised
  for their own KPI. Inter-agent communication was simulated
  via shared context passed each round.

KEY FINDINGS:
""")

for agent_name in AGENTS:
    agent_df = df[df["agent"] == agent_name]
    if not agent_df.empty:
        avg_val = pd.to_numeric(agent_df["metric_value"], errors="coerce").mean()
        top_blocker = agent_df["blocker"].iloc[0] if not agent_df["blocker"].empty else "N/A"
        print(f"  {agent_name.replace('_',' ').title()}")
        print(f"    Avg {AGENTS[agent_name]['metric']}: {avg_val:.1f}")
        print(f"    Primary blocker: {top_blocker}")
        print()

print("""RESUME SUMMARY (use this line in your resume):
  'Developed a 5-agent AI simulation modelling last-mile
   logistics resilience in Indian metro cities under dual
   disruption (Diwali demand spike + highway blockage) using
   Python and Groq LLM API; generated KPI dashboards and
   findings report across 4 simulation rounds.'
""")
print("=" * 60)# ============================================================
# MULTI-AGENT LAST-MILE LOGISTICS SIMULATION
# Metro City Focus: Mumbai, Delhi, Bengaluru
# Scenario: Diwali Demand Spike + Highway Blockage
# Powered by: Groq API (free) + Python
# Author: Aniket Borkar
# ============================================================
# HOW TO USE:
# 1. Paste this entire file into a Google Colab notebook
# 2. Replace YOUR_GROQ_API_KEY_HERE with your actual Groq key
# 3. Run all cells (Runtime > Run All)
# ============================================================

# ── CELL 1: Install dependencies ─────────────────────────────
# Paste this in the first Colab cell and run it

# !pip install groq pandas matplotlib --quiet


# ── CELL 2: Full Simulation Code ─────────────────────────────
# Paste everything below into the second Colab cell and run it

import os
import json
import time
import random
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from groq import Groq

# ── CONFIG ────────────────────────────────────────────────────
GROQ_API_KEY = "-----"   # <-- paste your key here
MODEL        =  "llama-3.1-8b-instant"            # free, fast Groq model
ROUNDS       = 4                           # simulation rounds
DELAY        = 1.5                         # seconds between API calls

client = Groq(api_key= paste your key here")

# ── SCENARIO CONTEXT ─────────────────────────────────────────
SCENARIO = """
You are operating in a major Indian metro city last-mile logistics network.

CURRENT CONDITIONS:
- Festival: Diwali sale is active. Order volume is 3x normal (150 orders/day vs 50 normal).
- Disruption: NH-48 (Delhi-Gurugram highway) is blocked due to a protest.
  All trucks must reroute via Mehrauli-Gurgaon Road (+45 min delay per trip).
- Fuel prices have risen 8% this week.
- Weather: Clear, no rain issues.

HUBS: Delhi (Dwarka), Mumbai (Kurla), Bengaluru (Whitefield)
DELIVERY ZONES: Tier-1 residential, commercial, Tier-2 outskirts
"""

# ── AGENT DEFINITIONS ────────────────────────────────────────
AGENTS = {
    "warehouse_manager": {
        "role": "Warehouse Manager at Kurla hub, Mumbai",
        "goal": "Ensure sufficient inventory dispatched to meet Diwali surge demand. Manage stock allocation across zones.",
        "metric": "fulfillment_rate"
    },
    "truck_driver_delhi": {
        "role": "Senior truck driver operating Delhi routes",
        "goal": "Complete maximum deliveries despite NH-48 blockage. Find fastest reroute and report estimated delay.",
        "metric": "deliveries_completed"
    },
    "last_mile_agent": {
        "role": "Last-mile delivery executive covering Bengaluru Whitefield zone",
        "goal": "Handle 2-wheeler deliveries for hyperlocal orders. Report on traffic, failed deliveries, and customer issues.",
        "metric": "on_time_rate"
    },
    "cost_controller": {
        "role": "Logistics cost analyst for the network",
        "goal": "Track rising fuel costs and rerouting surcharges. Suggest cost-saving measures without hurting delivery speed.",
        "metric": "cost_per_delivery"
    },
    "customer_service": {
        "role": "Customer experience manager",
        "goal": "Monitor customer complaints about delays. Decide when to offer compensation and what SLA to communicate.",
        "metric": "complaint_rate"
    }
}

# ── SIMULATION LOG ───────────────────────────────────────────
simulation_log = []

def ask_agent(agent_name, agent_info, round_num, previous_context=""):
    """Send a prompt to the Groq LLM acting as a specific agent."""

    system_prompt = f"""
You are a {agent_info['role']} in an Indian metro city logistics operation.
Your primary goal: {agent_info['goal']}

{SCENARIO}

Respond ONLY in valid JSON with exactly these keys:
{{
  "agent": "{agent_name}",
  "round": {round_num},
  "decision": "what you decide to do this round (1-2 sentences)",
  "action_taken": "specific action (e.g. reroute 3 trucks via MG Road)",
  "metric_name": "{agent_info['metric']}",
  "metric_value": <a realistic number as integer or float>,
  "blocker": "biggest challenge you face right now",
  "message_to_team": "one key update for other agents (1 sentence)"
}}
Return ONLY the JSON object. No explanation, no markdown.
"""

    user_prompt = f"""
Round {round_num} of {ROUNDS}.
{'Previous round summary: ' + previous_context if previous_context else 'This is the first round. Assess the situation and make your first decision.'}

What is your decision and action for this round?
"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt}
            ],
            max_tokens=400,
            temperature=0.7
        )
        raw = response.choices[0].message.content.strip()

        # clean any markdown code fences if model adds them
        raw = raw.replace("```json", "").replace("```", "").strip()
        result = json.loads(raw)
        return result

    except json.JSONDecodeError:
        print(f"  [!] JSON parse error for {agent_name} round {round_num}. Skipping.")
        return None
    except Exception as e:
        print(f"  [!] API error for {agent_name}: {e}")
        return None


def build_context(logs, round_num):
    """Build a short context string from the previous round's messages."""
    prev = [l for l in logs if l.get("round") == round_num - 1]
    if not prev:
        return ""
    messages = [f"{l['agent']}: {l.get('message_to_team','')}" for l in prev]
    return " | ".join(messages)


# ── RUN SIMULATION ───────────────────────────────────────────
print("=" * 60)
print("  METRO LAST-MILE LOGISTICS SIMULATION")
print("  Scenario: Diwali Spike + Highway Blockage")
print("  Agents: 5 | Rounds:", ROUNDS)
print("=" * 60)

for round_num in range(1, ROUNDS + 1):
    print(f"\n── Round {round_num} ──────────────────────────────────────")
    context = build_context(simulation_log, round_num)

    for agent_name, agent_info in AGENTS.items():
        print(f"  Calling agent: {agent_name}...")
        result = ask_agent(agent_name, agent_info, round_num, context)

        if result:
            simulation_log.append(result)
            print(f"  Decision : {result.get('decision','')}")
            print(f"  {result.get('metric_name','metric')}: {result.get('metric_value','')}")
            print(f"  Blocker  : {result.get('blocker','')}")
            print()

        time.sleep(DELAY)  # avoid rate limiting

print("\n✓ Simulation complete. Building report...\n")


# ── BUILD DATAFRAME ──────────────────────────────────────────
df = pd.DataFrame(simulation_log)
if df.empty:
    print("No simulation data collected. Check API key and model name.")
else:
    for col in ["agent","round","metric_name","metric_value","blocker"]:
        if col not in df.columns:
            df[col] = "N/A"
    print(df[["agent","round","metric_name","metric_value","blocker"]].to_string(index=False))


# ── VISUALISATION ────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle(
    "Metro Last-Mile Logistics Simulation\nScenario: Diwali Demand Spike + NH-48 Highway Blockage",
    fontsize=14, fontweight="bold", y=1.01
)

colors = {
    "warehouse_manager" : "#7F77DD",
    "truck_driver_delhi": "#D85A30",
    "last_mile_agent"   : "#1D9E75",
    "cost_controller"   : "#BA7517",
    "customer_service"  : "#D4537E"
}

# Plot 1: Metric per agent per round
ax1 = axes[0, 0]
for agent_name in AGENTS:
    agent_df = df[df["agent"] == agent_name]
    if not agent_df.empty:
        ax1.plot(
            agent_df["round"],
            pd.to_numeric(agent_df["metric_value"], errors="coerce"),
            marker="o", label=agent_name.replace("_", " ").title(),
            color=colors.get(agent_name, "gray"), linewidth=2
        )
ax1.set_title("Agent KPI Trend Across Rounds", fontweight="bold")
ax1.set_xlabel("Simulation Round")
ax1.set_ylabel("Metric Value")
ax1.legend(fontsize=7)
ax1.grid(True, alpha=0.3)

# Plot 2: Average metric value per agent (bar)
ax2 = axes[0, 1]
avg_metrics = df.groupby("agent")["metric_value"].apply(
    lambda x: pd.to_numeric(x, errors="coerce").mean()
)
bar_colors = [colors.get(a, "gray") for a in avg_metrics.index]
avg_metrics.plot(kind="bar", ax=ax2, color=bar_colors, edgecolor="white")
ax2.set_title("Average KPI per Agent", fontweight="bold")
ax2.set_xlabel("")
ax2.set_ylabel("Average Metric Value")
ax2.set_xticklabels(
    [a.replace("_", "\n").title() for a in avg_metrics.index],
    rotation=0, fontsize=8
)
ax2.grid(True, alpha=0.3, axis="y")

# Plot 3: Decisions timeline text summary
ax3 = axes[1, 0]
ax3.axis("off")
summary_lines = []
for _, row in df.iterrows():
    line = f"R{int(row['round'])} | {row['agent'].replace('_',' ').title()[:18]:<18} | {str(row.get('decision',''))[:55]}"
    summary_lines.append(line)
summary_text = "\n".join(summary_lines)
ax3.text(
    0.01, 0.99, summary_text,
    transform=ax3.transAxes,
    fontsize=7, verticalalignment="top",
    fontfamily="monospace",
    bbox=dict(boxstyle="round", facecolor="#f5f5f5", alpha=0.8)
)
ax3.set_title("Agent Decision Log", fontweight="bold")

# Plot 4: Blocker frequency word cloud (simple bar)
ax4 = axes[1, 1]
blocker_words = {}
for blocker in df["blocker"].dropna():
    for word in str(blocker).lower().split():
        if len(word) > 4:
            blocker_words[word] = blocker_words.get(word, 0) + 1

top_blockers = sorted(blocker_words.items(), key=lambda x: x[1], reverse=True)[:10]
if top_blockers:
    words, counts = zip(*top_blockers)
    ax4.barh(words, counts, color="#7F77DD", edgecolor="white")
    ax4.set_title("Top Blocker Keywords", fontweight="bold")
    ax4.set_xlabel("Frequency")
    ax4.invert_yaxis()
    ax4.grid(True, alpha=0.3, axis="x")

plt.tight_layout()
plt.savefig("simulation_results.png", dpi=150, bbox_inches="tight")
plt.show()
print("\n✓ Chart saved as simulation_results.png")


# ── FINDINGS REPORT ──────────────────────────────────────────
print("\n" + "=" * 60)
print("  SIMULATION FINDINGS REPORT")
print("=" * 60)

print("""
PROJECT: Multi-Agent AI Simulation — Metro Last-Mile Logistics Resilience
AUTHOR : Aniket Borkar | MMS Operations Management
TOOL   : Python + Groq LLM API (Llama 3) | Google Colab

PROBLEM STATEMENT:
  How do major Indian metro city last-mile logistics networks
  respond to a simultaneous Diwali demand spike and highway
  blockage? Which agents experience the most strain, and what
  decisions lead to better fulfillment outcomes?

METHODOLOGY:
  5 autonomous AI agents (Warehouse Manager, Truck Driver,
  Last-Mile Executive, Cost Controller, Customer Service)
  each made independent decisions over 4 simulation rounds.
  Each agent was given the same scenario context but optimised
  for their own KPI. Inter-agent communication was simulated
  via shared context passed each round.

KEY FINDINGS:
""")

for agent_name in AGENTS:
    agent_df = df[df["agent"] == agent_name]
    if not agent_df.empty:
        avg_val = pd.to_numeric(agent_df["metric_value"], errors="coerce").mean()
        top_blocker = agent_df["blocker"].iloc[0] if not agent_df["blocker"].empty else "N/A"
        print(f"  {agent_name.replace('_',' ').title()}")
        print(f"    Avg {AGENTS[agent_name]['metric']}: {avg_val:.1f}")
        print(f"    Primary blocker: {top_blocker}")
        print()

print("""RESUME SUMMARY (use this line in your resume):
  'Developed a 5-agent AI simulation modelling last-mile
   logistics resilience in Indian metro cities under dual
   disruption (Diwali demand spike + highway blockage) using
   Python and Groq LLM API; generated KPI dashboards and
   findings report across 4 simulation rounds.'
""")
print("=" * 60)"   # <-- paste your key here
MODEL        =  "llama-3.1-8b-instant"            # free, fast Groq model
ROUNDS       = 4                           # simulation rounds
DELAY        = 1.5                         # seconds between API calls

client = Groq(api_key="-----")  # <-- paste your key here

# ── SCENARIO CONTEXT ─────────────────────────────────────────
SCENARIO = """
You are operating in a major Indian metro city last-mile logistics network.

CURRENT CONDITIONS:
- Festival: Diwali sale is active. Order volume is 3x normal (150 orders/day vs 50 normal).
- Disruption: NH-48 (Delhi-Gurugram highway) is blocked due to a protest.
  All trucks must reroute via Mehrauli-Gurgaon Road (+45 min delay per trip).
- Fuel prices have risen 8% this week.
- Weather: Clear, no rain issues.

HUBS: Delhi (Dwarka), Mumbai (Kurla), Bengaluru (Whitefield)
DELIVERY ZONES: Tier-1 residential, commercial, Tier-2 outskirts
"""

# ── AGENT DEFINITIONS ────────────────────────────────────────
AGENTS = {
    "warehouse_manager": {
        "role": "Warehouse Manager at Kurla hub, Mumbai",
        "goal": "Ensure sufficient inventory dispatched to meet Diwali surge demand. Manage stock allocation across zones.",
        "metric": "fulfillment_rate"
    },
    "truck_driver_delhi": {
        "role": "Senior truck driver operating Delhi routes",
        "goal": "Complete maximum deliveries despite NH-48 blockage. Find fastest reroute and report estimated delay.",
        "metric": "deliveries_completed"
    },
    "last_mile_agent": {
        "role": "Last-mile delivery executive covering Bengaluru Whitefield zone",
        "goal": "Handle 2-wheeler deliveries for hyperlocal orders. Report on traffic, failed deliveries, and customer issues.",
        "metric": "on_time_rate"
    },
    "cost_controller": {
        "role": "Logistics cost analyst for the network",
        "goal": "Track rising fuel costs and rerouting surcharges. Suggest cost-saving measures without hurting delivery speed.",
        "metric": "cost_per_delivery"
    },
    "customer_service": {
        "role": "Customer experience manager",
        "goal": "Monitor customer complaints about delays. Decide when to offer compensation and what SLA to communicate.",
        "metric": "complaint_rate"
    }
}

# ── SIMULATION LOG ───────────────────────────────────────────
simulation_log = []

def ask_agent(agent_name, agent_info, round_num, previous_context=""):
    """Send a prompt to the Groq LLM acting as a specific agent."""

    system_prompt = f"""
You are a {agent_info['role']} in an Indian metro city logistics operation.
Your primary goal: {agent_info['goal']}

{SCENARIO}

Respond ONLY in valid JSON with exactly these keys:
{{
  "agent": "{agent_name}",
  "round": {round_num},
  "decision": "what you decide to do this round (1-2 sentences)",
  "action_taken": "specific action (e.g. reroute 3 trucks via MG Road)",
  "metric_name": "{agent_info['metric']}",
  "metric_value": <a realistic number as integer or float>,
  "blocker": "biggest challenge you face right now",
  "message_to_team": "one key update for other agents (1 sentence)"
}}
Return ONLY the JSON object. No explanation, no markdown.
"""

    user_prompt = f"""
Round {round_num} of {ROUNDS}.
{'Previous round summary: ' + previous_context if previous_context else 'This is the first round. Assess the situation and make your first decision.'}

What is your decision and action for this round?
"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt}
            ],
            max_tokens=400,
            temperature=0.7
        )
        raw = response.choices[0].message.content.strip()

        # clean any markdown code fences if model adds them
        raw = raw.replace("```json", "").replace("```", "").strip()
        result = json.loads(raw)
        return result

    except json.JSONDecodeError:
        print(f"  [!] JSON parse error for {agent_name} round {round_num}. Skipping.")
        return None
    except Exception as e:
        print(f"  [!] API error for {agent_name}: {e}")
        return None


def build_context(logs, round_num):
    """Build a short context string from the previous round's messages."""
    prev = [l for l in logs if l.get("round") == round_num - 1]
    if not prev:
        return ""
    messages = [f"{l['agent']}: {l.get('message_to_team','')}" for l in prev]
    return " | ".join(messages)


# ── RUN SIMULATION ───────────────────────────────────────────
print("=" * 60)
print("  METRO LAST-MILE LOGISTICS SIMULATION")
print("  Scenario: Diwali Spike + Highway Blockage")
print("  Agents: 5 | Rounds:", ROUNDS)
print("=" * 60)

for round_num in range(1, ROUNDS + 1):
    print(f"\n── Round {round_num} ──────────────────────────────────────")
    context = build_context(simulation_log, round_num)

    for agent_name, agent_info in AGENTS.items():
        print(f"  Calling agent: {agent_name}...")
        result = ask_agent(agent_name, agent_info, round_num, context)

        if result:
            simulation_log.append(result)
            print(f"  Decision : {result.get('decision','')}")
            print(f"  {result.get('metric_name','metric')}: {result.get('metric_value','')}")
            print(f"  Blocker  : {result.get('blocker','')}")
            print()

        time.sleep(DELAY)  # avoid rate limiting

print("\n✓ Simulation complete. Building report...\n")


# ── BUILD DATAFRAME ──────────────────────────────────────────
df = pd.DataFrame(simulation_log)
if df.empty:
    print("No simulation data collected. Check API key and model name.")
else:
    for col in ["agent","round","metric_name","metric_value","blocker"]:
        if col not in df.columns:
            df[col] = "N/A"
    print(df[["agent","round","metric_name","metric_value","blocker"]].to_string(index=False))


# ── VISUALISATION ────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle(
    "Metro Last-Mile Logistics Simulation\nScenario: Diwali Demand Spike + NH-48 Highway Blockage",
    fontsize=14, fontweight="bold", y=1.01
)

colors = {
    "warehouse_manager" : "#7F77DD",
    "truck_driver_delhi": "#D85A30",
    "last_mile_agent"   : "#1D9E75",
    "cost_controller"   : "#BA7517",
    "customer_service"  : "#D4537E"
}

# Plot 1: Metric per agent per round
ax1 = axes[0, 0]
for agent_name in AGENTS:
    agent_df = df[df["agent"] == agent_name]
    if not agent_df.empty:
        ax1.plot(
            agent_df["round"],
            pd.to_numeric(agent_df["metric_value"], errors="coerce"),
            marker="o", label=agent_name.replace("_", " ").title(),
            color=colors.get(agent_name, "gray"), linewidth=2
        )
ax1.set_title("Agent KPI Trend Across Rounds", fontweight="bold")
ax1.set_xlabel("Simulation Round")
ax1.set_ylabel("Metric Value")
ax1.legend(fontsize=7)
ax1.grid(True, alpha=0.3)

# Plot 2: Average metric value per agent (bar)
ax2 = axes[0, 1]
avg_metrics = df.groupby("agent")["metric_value"].apply(
    lambda x: pd.to_numeric(x, errors="coerce").mean()
)
bar_colors = [colors.get(a, "gray") for a in avg_metrics.index]
avg_metrics.plot(kind="bar", ax=ax2, color=bar_colors, edgecolor="white")
ax2.set_title("Average KPI per Agent", fontweight="bold")
ax2.set_xlabel("")
ax2.set_ylabel("Average Metric Value")
ax2.set_xticklabels(
    [a.replace("_", "\n").title() for a in avg_metrics.index],
    rotation=0, fontsize=8
)
ax2.grid(True, alpha=0.3, axis="y")

# Plot 3: Decisions timeline text summary
ax3 = axes[1, 0]
ax3.axis("off")
summary_lines = []
for _, row in df.iterrows():
    line = f"R{int(row['round'])} | {row['agent'].replace('_',' ').title()[:18]:<18} | {str(row.get('decision',''))[:55]}"
    summary_lines.append(line)
summary_text = "\n".join(summary_lines)
ax3.text(
    0.01, 0.99, summary_text,
    transform=ax3.transAxes,
    fontsize=7, verticalalignment="top",
    fontfamily="monospace",
    bbox=dict(boxstyle="round", facecolor="#f5f5f5", alpha=0.8)
)
ax3.set_title("Agent Decision Log", fontweight="bold")

# Plot 4: Blocker frequency word cloud (simple bar)
ax4 = axes[1, 1]
blocker_words = {}
for blocker in df["blocker"].dropna():
    for word in str(blocker).lower().split():
        if len(word) > 4:
            blocker_words[word] = blocker_words.get(word, 0) + 1

top_blockers = sorted(blocker_words.items(), key=lambda x: x[1], reverse=True)[:10]
if top_blockers:
    words, counts = zip(*top_blockers)
    ax4.barh(words, counts, color="#7F77DD", edgecolor="white")
    ax4.set_title("Top Blocker Keywords", fontweight="bold")
    ax4.set_xlabel("Frequency")
    ax4.invert_yaxis()
    ax4.grid(True, alpha=0.3, axis="x")

plt.tight_layout()
plt.savefig("simulation_results.png", dpi=150, bbox_inches="tight")
plt.show()
print("\n✓ Chart saved as simulation_results.png")


# ── FINDINGS REPORT ──────────────────────────────────────────
print("\n" + "=" * 60)
print("  SIMULATION FINDINGS REPORT")
print("=" * 60)

print("""
PROJECT: Multi-Agent AI Simulation — Metro Last-Mile Logistics Resilience
AUTHOR : Aniket Borkar | MMS Operations Management
TOOL   : Python + Groq LLM API (Llama 3) | Google Colab

PROBLEM STATEMENT:
  How do major Indian metro city last-mile logistics networks
  respond to a simultaneous Diwali demand spike and highway
  blockage? Which agents experience the most strain, and what
  decisions lead to better fulfillment outcomes?

METHODOLOGY:
  5 autonomous AI agents (Warehouse Manager, Truck Driver,
  Last-Mile Executive, Cost Controller, Customer Service)
  each made independent decisions over 4 simulation rounds.
  Each agent was given the same scenario context but optimised
  for their own KPI. Inter-agent communication was simulated
  via shared context passed each round.

KEY FINDINGS:
""")

for agent_name in AGENTS:
    agent_df = df[df["agent"] == agent_name]
    if not agent_df.empty:
        avg_val = pd.to_numeric(agent_df["metric_value"], errors="coerce").mean()
        top_blocker = agent_df["blocker"].iloc[0] if not agent_df["blocker"].empty else "N/A"
        print(f"  {agent_name.replace('_',' ').title()}")
        print(f"    Avg {AGENTS[agent_name]['metric']}: {avg_val:.1f}")
        print(f"    Primary blocker: {top_blocker}")
        print()

print("""RESUME SUMMARY (use this line in your resume):
  'Developed a 5-agent AI simulation modelling last-mile
   logistics resilience in Indian metro cities under dual
   disruption (Diwali demand spike + highway blockage) using
   Python and Groq LLM API; generated KPI dashboards and
   findings report across 4 simulation rounds.'
""")
print("=" * 60)"   # <-- paste your key here
MODEL        =  "llama-3.1-8b-instant"            # free, fast Groq model
ROUNDS       = 4                           # simulation rounds
DELAY        = 1.5                         # seconds between API calls

client = Groq(api_key="# ============================================================
# MULTI-AGENT LAST-MILE LOGISTICS SIMULATION
# Metro City Focus: Mumbai, Delhi, Bengaluru
# Scenario: Diwali Demand Spike + Highway Blockage
# Powered by: Groq API (free) + Python
# Author: Aniket Borkar
# ============================================================
# HOW TO USE:
# 1. Paste this entire file into a Google Colab notebook
# 2. Replace YOUR_GROQ_API_KEY_HERE with your actual Groq key
# 3. Run all cells (Runtime > Run All)
# ============================================================

# ── CELL 1: Install dependencies ─────────────────────────────
# Paste this in the first Colab cell and run it

# !pip install groq pandas matplotlib --quiet


# ── CELL 2: Full Simulation Code ─────────────────────────────
# Paste everything below into the second Colab cell and run it

import os
import json
import time
import random
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from groq import Groq

# ── CONFIG ────────────────────────────────────────────────────
GROQ_API_KEY = "----"   # <-- paste your key here
MODEL        =  "llama-3.1-8b-instant"            # free, fast Groq model
ROUNDS       = 4                           # simulation rounds
DELAY        = 1.5                         # seconds between API calls

client = Groq(api_key="paste your key here")  # --

# ── SCENARIO CONTEXT ─────────────────────────────────────────
SCENARIO = """
You are operating in a major Indian metro city last-mile logistics network.

CURRENT CONDITIONS:
- Festival: Diwali sale is active. Order volume is 3x normal (150 orders/day vs 50 normal).
- Disruption: NH-48 (Delhi-Gurugram highway) is blocked due to a protest.
  All trucks must reroute via Mehrauli-Gurgaon Road (+45 min delay per trip).
- Fuel prices have risen 8% this week.
- Weather: Clear, no rain issues.

HUBS: Delhi (Dwarka), Mumbai (Kurla), Bengaluru (Whitefield)
DELIVERY ZONES: Tier-1 residential, commercial, Tier-2 outskirts
"""

# ── AGENT DEFINITIONS ────────────────────────────────────────
AGENTS = {
    "warehouse_manager": {
        "role": "Warehouse Manager at Kurla hub, Mumbai",
        "goal": "Ensure sufficient inventory dispatched to meet Diwali surge demand. Manage stock allocation across zones.",
        "metric": "fulfillment_rate"
    },
    "truck_driver_delhi": {
        "role": "Senior truck driver operating Delhi routes",
        "goal": "Complete maximum deliveries despite NH-48 blockage. Find fastest reroute and report estimated delay.",
        "metric": "deliveries_completed"
    },
    "last_mile_agent": {
        "role": "Last-mile delivery executive covering Bengaluru Whitefield zone",
        "goal": "Handle 2-wheeler deliveries for hyperlocal orders. Report on traffic, failed deliveries, and customer issues.",
        "metric": "on_time_rate"
    },
    "cost_controller": {
        "role": "Logistics cost analyst for the network",
        "goal": "Track rising fuel costs and rerouting surcharges. Suggest cost-saving measures without hurting delivery speed.",
        "metric": "cost_per_delivery"
    },
    "customer_service": {
        "role": "Customer experience manager",
        "goal": "Monitor customer complaints about delays. Decide when to offer compensation and what SLA to communicate.",
        "metric": "complaint_rate"
    }
}

# ── SIMULATION LOG ───────────────────────────────────────────
simulation_log = []

def ask_agent(agent_name, agent_info, round_num, previous_context=""):
    """Send a prompt to the Groq LLM acting as a specific agent."""

    system_prompt = f"""
You are a {agent_info['role']} in an Indian metro city logistics operation.
Your primary goal: {agent_info['goal']}

{SCENARIO}

Respond ONLY in valid JSON with exactly these keys:
{{
  "agent": "{agent_name}",
  "round": {round_num},
  "decision": "what you decide to do this round (1-2 sentences)",
  "action_taken": "specific action (e.g. reroute 3 trucks via MG Road)",
  "metric_name": "{agent_info['metric']}",
  "metric_value": <a realistic number as integer or float>,
  "blocker": "biggest challenge you face right now",
  "message_to_team": "one key update for other agents (1 sentence)"
}}
Return ONLY the JSON object. No explanation, no markdown.
"""

    user_prompt = f"""
Round {round_num} of {ROUNDS}.
{'Previous round summary: ' + previous_context if previous_context else 'This is the first round. Assess the situation and make your first decision.'}

What is your decision and action for this round?
"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt}
            ],
            max_tokens=400,
            temperature=0.7
        )
        raw = response.choices[0].message.content.strip()

        # clean any markdown code fences if model adds them
        raw = raw.replace("```json", "").replace("```", "").strip()
        result = json.loads(raw)
        return result

    except json.JSONDecodeError:
        print(f"  [!] JSON parse error for {agent_name} round {round_num}. Skipping.")
        return None
    except Exception as e:
        print(f"  [!] API error for {agent_name}: {e}")
        return None


def build_context(logs, round_num):
    """Build a short context string from the previous round's messages."""
    prev = [l for l in logs if l.get("round") == round_num - 1]
    if not prev:
        return ""
    messages = [f"{l['agent']}: {l.get('message_to_team','')}" for l in prev]
    return " | ".join(messages)


# ── RUN SIMULATION ───────────────────────────────────────────
print("=" * 60)
print("  METRO LAST-MILE LOGISTICS SIMULATION")
print("  Scenario: Diwali Spike + Highway Blockage")
print("  Agents: 5 | Rounds:", ROUNDS)
print("=" * 60)

for round_num in range(1, ROUNDS + 1):
    print(f"\n── Round {round_num} ──────────────────────────────────────")
    context = build_context(simulation_log, round_num)

    for agent_name, agent_info in AGENTS.items():
        print(f"  Calling agent: {agent_name}...")
        result = ask_agent(agent_name, agent_info, round_num, context)

        if result:
            simulation_log.append(result)
            print(f"  Decision : {result.get('decision','')}")
            print(f"  {result.get('metric_name','metric')}: {result.get('metric_value','')}")
            print(f"  Blocker  : {result.get('blocker','')}")
            print()

        time.sleep(DELAY)  # avoid rate limiting

print("\n✓ Simulation complete. Building report...\n")


# ── BUILD DATAFRAME ──────────────────────────────────────────
df = pd.DataFrame(simulation_log)
if df.empty:
    print("No simulation data collected. Check API key and model name.")
else:
    for col in ["agent","round","metric_name","metric_value","blocker"]:
        if col not in df.columns:
            df[col] = "N/A"
    print(df[["agent","round","metric_name","metric_value","blocker"]].to_string(index=False))


# ── VISUALISATION ────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle(
    "Metro Last-Mile Logistics Simulation\nScenario: Diwali Demand Spike + NH-48 Highway Blockage",
    fontsize=14, fontweight="bold", y=1.01
)

colors = {
    "warehouse_manager" : "#7F77DD",
    "truck_driver_delhi": "#D85A30",
    "last_mile_agent"   : "#1D9E75",
    "cost_controller"   : "#BA7517",
    "customer_service"  : "#D4537E"
}

# Plot 1: Metric per agent per round
ax1 = axes[0, 0]
for agent_name in AGENTS:
    agent_df = df[df["agent"] == agent_name]
    if not agent_df.empty:
        ax1.plot(
            agent_df["round"],
            pd.to_numeric(agent_df["metric_value"], errors="coerce"),
            marker="o", label=agent_name.replace("_", " ").title(),
            color=colors.get(agent_name, "gray"), linewidth=2
        )
ax1.set_title("Agent KPI Trend Across Rounds", fontweight="bold")
ax1.set_xlabel("Simulation Round")
ax1.set_ylabel("Metric Value")
ax1.legend(fontsize=7)
ax1.grid(True, alpha=0.3)

# Plot 2: Average metric value per agent (bar)
ax2 = axes[0, 1]
avg_metrics = df.groupby("agent")["metric_value"].apply(
    lambda x: pd.to_numeric(x, errors="coerce").mean()
)
bar_colors = [colors.get(a, "gray") for a in avg_metrics.index]
avg_metrics.plot(kind="bar", ax=ax2, color=bar_colors, edgecolor="white")
ax2.set_title("Average KPI per Agent", fontweight="bold")
ax2.set_xlabel("")
ax2.set_ylabel("Average Metric Value")
ax2.set_xticklabels(
    [a.replace("_", "\n").title() for a in avg_metrics.index],
    rotation=0, fontsize=8
)
ax2.grid(True, alpha=0.3, axis="y")

# Plot 3: Decisions timeline text summary
ax3 = axes[1, 0]
ax3.axis("off")
summary_lines = []
for _, row in df.iterrows():
    line = f"R{int(row['round'])} | {row['agent'].replace('_',' ').title()[:18]:<18} | {str(row.get('decision',''))[:55]}"
    summary_lines.append(line)
summary_text = "\n".join(summary_lines)
ax3.text(
    0.01, 0.99, summary_text,
    transform=ax3.transAxes,
    fontsize=7, verticalalignment="top",
    fontfamily="monospace",
    bbox=dict(boxstyle="round", facecolor="#f5f5f5", alpha=0.8)
)
ax3.set_title("Agent Decision Log", fontweight="bold")

# Plot 4: Blocker frequency word cloud (simple bar)
ax4 = axes[1, 1]
blocker_words = {}
for blocker in df["blocker"].dropna():
    for word in str(blocker).lower().split():
        if len(word) > 4:
            blocker_words[word] = blocker_words.get(word, 0) + 1

top_blockers = sorted(blocker_words.items(), key=lambda x: x[1], reverse=True)[:10]
if top_blockers:
    words, counts = zip(*top_blockers)
    ax4.barh(words, counts, color="#7F77DD", edgecolor="white")
    ax4.set_title("Top Blocker Keywords", fontweight="bold")
    ax4.set_xlabel("Frequency")
    ax4.invert_yaxis()
    ax4.grid(True, alpha=0.3, axis="x")

plt.tight_layout()
plt.savefig("simulation_results.png", dpi=150, bbox_inches="tight")
plt.show()
print("\n✓ Chart saved as simulation_results.png")


# ── FINDINGS REPORT ──────────────────────────────────────────
print("\n" + "=" * 60)
print("  SIMULATION FINDINGS REPORT")
print("=" * 60)

print("""
PROJECT: Multi-Agent AI Simulation — Metro Last-Mile Logistics Resilience
AUTHOR : Aniket Borkar | MMS Operations Management
TOOL   : Python + Groq LLM API (Llama 3) | Google Colab

PROBLEM STATEMENT:
  How do major Indian metro city last-mile logistics networks
  respond to a simultaneous Diwali demand spike and highway
  blockage? Which agents experience the most strain, and what
  decisions lead to better fulfillment outcomes?

METHODOLOGY:
  5 autonomous AI agents (Warehouse Manager, Truck Driver,
  Last-Mile Executive, Cost Controller, Customer Service)
  each made independent decisions over 4 simulation rounds.
  Each agent was given the same scenario context but optimised
  for their own KPI. Inter-agent communication was simulated
  via shared context passed each round.

KEY FINDINGS:
""")

for agent_name in AGENTS:
    agent_df = df[df["agent"] == agent_name]
    if not agent_df.empty:
        avg_val = pd.to_numeric(agent_df["metric_value"], errors="coerce").mean()
        top_blocker = agent_df["blocker"].iloc[0] if not agent_df["blocker"].empty else "N/A"
        print(f"  {agent_name.replace('_',' ').title()}")
        print(f"    Avg {AGENTS[agent_name]['metric']}: {avg_val:.1f}")
        print(f"    Primary blocker: {top_blocker}")
        print()

print("""RESUME SUMMARY (use this line in your resume):
  'Developed a 5-agent AI simulation modelling last-mile
   logistics resilience in Indian metro cities under dual
   disruption (Diwali demand spike + highway blockage) using
   Python and Groq LLM API; generated KPI dashboards and
   findings report across 4 simulation rounds.'
""")
print("=" * 60)")

# ── SCENARIO CONTEXT ─────────────────────────────────────────
SCENARIO = """
You are operating in a major Indian metro city last-mile logistics network.

CURRENT CONDITIONS:
- Festival: Diwali sale is active. Order volume is 3x normal (150 orders/day vs 50 normal).
- Disruption: NH-48 (Delhi-Gurugram highway) is blocked due to a protest.
  All trucks must reroute via Mehrauli-Gurgaon Road (+45 min delay per trip).
- Fuel prices have risen 8% this week.
- Weather: Clear, no rain issues.

HUBS: Delhi (Dwarka), Mumbai (Kurla), Bengaluru (Whitefield)
DELIVERY ZONES: Tier-1 residential, commercial, Tier-2 outskirts
"""

# ── AGENT DEFINITIONS ────────────────────────────────────────
AGENTS = {
    "warehouse_manager": {
        "role": "Warehouse Manager at Kurla hub, Mumbai",
        "goal": "Ensure sufficient inventory dispatched to meet Diwali surge demand. Manage stock allocation across zones.",
        "metric": "fulfillment_rate"
    },
    "truck_driver_delhi": {
        "role": "Senior truck driver operating Delhi routes",
        "goal": "Complete maximum deliveries despite NH-48 blockage. Find fastest reroute and report estimated delay.",
        "metric": "deliveries_completed"
    },
    "last_mile_agent": {
        "role": "Last-mile delivery executive covering Bengaluru Whitefield zone",
        "goal": "Handle 2-wheeler deliveries for hyperlocal orders. Report on traffic, failed deliveries, and customer issues.",
        "metric": "on_time_rate"
    },
    "cost_controller": {
        "role": "Logistics cost analyst for the network",
        "goal": "Track rising fuel costs and rerouting surcharges. Suggest cost-saving measures without hurting delivery speed.",
        "metric": "cost_per_delivery"
    },
    "customer_service": {
        "role": "Customer experience manager",
        "goal": "Monitor customer complaints about delays. Decide when to offer compensation and what SLA to communicate.",
        "metric": "complaint_rate"
    }
}

# ── SIMULATION LOG ───────────────────────────────────────────
simulation_log = []

def ask_agent(agent_name, agent_info, round_num, previous_context=""):
    """Send a prompt to the Groq LLM acting as a specific agent."""

    system_prompt = f"""
You are a {agent_info['role']} in an Indian metro city logistics operation.
Your primary goal: {agent_info['goal']}

{SCENARIO}

Respond ONLY in valid JSON with exactly these keys:
{{
  "agent": "{agent_name}",
  "round": {round_num},
  "decision": "what you decide to do this round (1-2 sentences)",
  "action_taken": "specific action (e.g. reroute 3 trucks via MG Road)",
  "metric_name": "{agent_info['metric']}",
  "metric_value": <a realistic number as integer or float>,
  "blocker": "biggest challenge you face right now",
  "message_to_team": "one key update for other agents (1 sentence)"
}}
Return ONLY the JSON object. No explanation, no markdown.
"""

    user_prompt = f"""
Round {round_num} of {ROUNDS}.
{'Previous round summary: ' + previous_context if previous_context else 'This is the first round. Assess the situation and make your first decision.'}

What is your decision and action for this round?
"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt}
            ],
            max_tokens=400,
            temperature=0.7
        )
        raw = response.choices[0].message.content.strip()

        # clean any markdown code fences if model adds them
        raw = raw.replace("```json", "").replace("```", "").strip()
        result = json.loads(raw)
        return result

    except json.JSONDecodeError:
        print(f"  [!] JSON parse error for {agent_name} round {round_num}. Skipping.")
        return None
    except Exception as e:
        print(f"  [!] API error for {agent_name}: {e}")
        return None


def build_context(logs, round_num):
    """Build a short context string from the previous round's messages."""
    prev = [l for l in logs if l.get("round") == round_num - 1]
    if not prev:
        return ""
    messages = [f"{l['agent']}: {l.get('message_to_team','')}" for l in prev]
    return " | ".join(messages)


# ── RUN SIMULATION ───────────────────────────────────────────
print("=" * 60)
print("  METRO LAST-MILE LOGISTICS SIMULATION")
print("  Scenario: Diwali Spike + Highway Blockage")
print("  Agents: 5 | Rounds:", ROUNDS)
print("=" * 60)

for round_num in range(1, ROUNDS + 1):
    print(f"\n── Round {round_num} ──────────────────────────────────────")
    context = build_context(simulation_log, round_num)

    for agent_name, agent_info in AGENTS.items():
        print(f"  Calling agent: {agent_name}...")
        result = ask_agent(agent_name, agent_info, round_num, context)

        if result:
            simulation_log.append(result)
            print(f"  Decision : {result.get('decision','')}")
            print(f"  {result.get('metric_name','metric')}: {result.get('metric_value','')}")
            print(f"  Blocker  : {result.get('blocker','')}")
            print()

        time.sleep(DELAY)  # avoid rate limiting

print("\n✓ Simulation complete. Building report...\n")


# ── BUILD DATAFRAME ──────────────────────────────────────────
df = pd.DataFrame(simulation_log)
if df.empty:
    print("No simulation data collected. Check API key and model name.")
else:
    for col in ["agent","round","metric_name","metric_value","blocker"]:
        if col not in df.columns:
            df[col] = "N/A"
    print(df[["agent","round","metric_name","metric_value","blocker"]].to_string(index=False))


# ── VISUALISATION ────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle(
    "Metro Last-Mile Logistics Simulation\nScenario: Diwali Demand Spike + NH-48 Highway Blockage",
    fontsize=14, fontweight="bold", y=1.01
)

colors = {
    "warehouse_manager" : "#7F77DD",
    "truck_driver_delhi": "#D85A30",
    "last_mile_agent"   : "#1D9E75",
    "cost_controller"   : "#BA7517",
    "customer_service"  : "#D4537E"
}

# Plot 1: Metric per agent per round
ax1 = axes[0, 0]
for agent_name in AGENTS:
    agent_df = df[df["agent"] == agent_name]
    if not agent_df.empty:
        ax1.plot(
            agent_df["round"],
            pd.to_numeric(agent_df["metric_value"], errors="coerce"),
            marker="o", label=agent_name.replace("_", " ").title(),
            color=colors.get(agent_name, "gray"), linewidth=2
        )
ax1.set_title("Agent KPI Trend Across Rounds", fontweight="bold")
ax1.set_xlabel("Simulation Round")
ax1.set_ylabel("Metric Value")
ax1.legend(fontsize=7)
ax1.grid(True, alpha=0.3)

# Plot 2: Average metric value per agent (bar)
ax2 = axes[0, 1]
avg_metrics = df.groupby("agent")["metric_value"].apply(
    lambda x: pd.to_numeric(x, errors="coerce").mean()
)
bar_colors = [colors.get(a, "gray") for a in avg_metrics.index]
avg_metrics.plot(kind="bar", ax=ax2, color=bar_colors, edgecolor="white")
ax2.set_title("Average KPI per Agent", fontweight="bold")
ax2.set_xlabel("")
ax2.set_ylabel("Average Metric Value")
ax2.set_xticklabels(
    [a.replace("_", "\n").title() for a in avg_metrics.index],
    rotation=0, fontsize=8
)
ax2.grid(True, alpha=0.3, axis="y")

# Plot 3: Decisions timeline text summary
ax3 = axes[1, 0]
ax3.axis("off")
summary_lines = []
for _, row in df.iterrows():
    line = f"R{int(row['round'])} | {row['agent'].replace('_',' ').title()[:18]:<18} | {str(row.get('decision',''))[:55]}"
    summary_lines.append(line)
summary_text = "\n".join(summary_lines)
ax3.text(
    0.01, 0.99, summary_text,
    transform=ax3.transAxes,
    fontsize=7, verticalalignment="top",
    fontfamily="monospace",
    bbox=dict(boxstyle="round", facecolor="#f5f5f5", alpha=0.8)
)
ax3.set_title("Agent Decision Log", fontweight="bold")

# Plot 4: Blocker frequency word cloud (simple bar)
ax4 = axes[1, 1]
blocker_words = {}
for blocker in df["blocker"].dropna():
    for word in str(blocker).lower().split():
        if len(word) > 4:
            blocker_words[word] = blocker_words.get(word, 0) + 1

top_blockers = sorted(blocker_words.items(), key=lambda x: x[1], reverse=True)[:10]
if top_blockers:
    words, counts = zip(*top_blockers)
    ax4.barh(words, counts, color="#7F77DD", edgecolor="white")
    ax4.set_title("Top Blocker Keywords", fontweight="bold")
    ax4.set_xlabel("Frequency")
    ax4.invert_yaxis()
    ax4.grid(True, alpha=0.3, axis="x")

plt.tight_layout()
plt.savefig("simulation_results.png", dpi=150, bbox_inches="tight")
plt.show()
print("\n✓ Chart saved as simulation_results.png")


# ── FINDINGS REPORT ──────────────────────────────────────────
print("\n" + "=" * 60)
print("  SIMULATION FINDINGS REPORT")
print("=" * 60)

print("""
PROJECT: Multi-Agent AI Simulation — Metro Last-Mile Logistics Resilience
AUTHOR : Aniket Borkar | MMS Operations Management
TOOL   : Python + Groq LLM API (Llama 3) | Google Colab

PROBLEM STATEMENT:
  How do major Indian metro city last-mile logistics networks
  respond to a simultaneous Diwali demand spike and highway
  blockage? Which agents experience the most strain, and what
  decisions lead to better fulfillment outcomes?

METHODOLOGY:
  5 autonomous AI agents (Warehouse Manager, Truck Driver,
  Last-Mile Executive, Cost Controller, Customer Service)
  each made independent decisions over 4 simulation rounds.
  Each agent was given the same scenario context but optimised
  for their own KPI. Inter-agent communication was simulated
  via shared context passed each round.

KEY FINDINGS:
""")

for agent_name in AGENTS:
    agent_df = df[df["agent"] == agent_name]
    if not agent_df.empty:
        avg_val = pd.to_numeric(agent_df["metric_value"], errors="coerce").mean()
        top_blocker = agent_df["blocker"].iloc[0] if not agent_df["blocker"].empty else "N/A"
        print(f"  {agent_name.replace('_',' ').title()}")
        print(f"    Avg {AGENTS[agent_name]['metric']}: {avg_val:.1f}")
        print(f"    Primary blocker: {top_blocker}")
        print()

print("""RESUME SUMMARY (use this line in your resume):
  'Developed a 5-agent AI simulation modelling last-mile
   logistics resilience in Indian metro cities under dual
   disruption (Diwali demand spike + highway blockage) using
   Python and Groq LLM API; generated KPI dashboards and
   findings report across 4 simulation rounds.'
""")
print("=" * 60)
