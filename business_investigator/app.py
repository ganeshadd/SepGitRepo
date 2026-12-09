
import streamlit as st
import requests
import json
import os
from datetime import datetime, timezone

MODEL = "llama3.2:3b"
MEMORY_FILE = "agent_memory.json"

# ---------------- BUSINESS DATA ----------------

DATA = {
    "revenue": {"last_month": 820000, "previous_month": 1000000},
}

def analyze_revenue():
    revenue = DATA["revenue"]
    previous_month = revenue["previous_month"]
    last_month = revenue["last_month"]
    change = last_month - previous_month
    change_percent = (change / previous_month * 100) if previous_month else None

    return {
        "previous_month": previous_month,
        "last_month": last_month,
        "change": change,
        "change_percent": change_percent,
    }


TOOLS = {"revenue": analyze_revenue}

# ---------------- LOCAL LLM ----------------

def ask_llm(prompt):
    response = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False
        },
        timeout=180
    )
    response.raise_for_status()
    return response.json()["message"]["content"]

# ---------------- MEMORY ----------------

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            memory = json.load(f)
        if "runs" in memory:
            return memory
        lesson = memory.get("lesson")
        return {"runs": [{"lesson": lesson}]} if lesson else {"runs": []}
    return {"runs": []}

def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)

# ---------------- AGENT ----------------

def run_agent():
    memory = load_memory()

    st.subheader("1. PLAN")
    plan = ["revenue"]

    st.write("Agent plan:", plan)

    st.subheader("2. ANALYZE")
    results = {}

    for tool in plan:
        with st.status(f"Running tool: {tool}", expanded=True):
            results[tool] = TOOLS[tool]()
            st.write(results[tool])

    st.subheader("3. REFLECT")

    reflection_prompt = f"""
    You investigated month-over-month revenue using these results:
    {json.dumps(results)}

    Give one short lesson based only on the revenue figures. Do not mention
    regions, products, customers, costs, or causes that are not in the data.
    """

    lesson = ask_llm(reflection_prompt)
    memory["runs"].append({
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "revenue": results["revenue"],
        "lesson": lesson,
    })
    save_memory(memory)

    st.success(f"Saved run {len(memory['runs'])} to persistent memory.")
    st.write("Memory:", memory["runs"])

    st.subheader("4. REPORT")

    report_prompt = f"""
    Act as a business analyst reporting to a CEO.
    Use only this month-over-month revenue evidence: {json.dumps(results)}.
    Write:
    1. The revenue change and percentage change
    2. Three practical actions focused on understanding or addressing revenue
    3. What evidence supports the finding
    4. What still needs verification
    Do not infer causes or refer to regions, products, customers, or costs.
    """

    report = ask_llm(report_prompt)
    st.markdown(report)

# ---------------- APP ----------------

st.title("🕵️ AI Revenue Drop Investigator")
st.write("Investigate the month-over-month revenue change using revenue data only.")

if st.button("Run Investigation"):
    try:
        run_agent()
    except requests.exceptions.ConnectionError:
        st.error("Ollama is not running. Open Ollama and try again.")
    except Exception as e:
        st.error(f"Something went wrong: {e}")

if st.button("Reset Agent Memory"):
    save_memory({"runs": []})
    st.success("Memory cleared. Next run starts fresh.")
