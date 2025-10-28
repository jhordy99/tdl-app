import json
import os
import time
from typing import List, Dict

import streamlit as st


# ---- Persistence helpers ----

def get_data_path() -> str:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "tasks.json")


def load_tasks() -> List[Dict]:
    path = get_data_path()
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
    except Exception:
        pass
    return []


def save_tasks(tasks: List[Dict]):
    path = get_data_path()
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(tasks, f, ensure_ascii=False, indent=2)
    except Exception as e:
        st.toast(f"Gagal menyimpan: {e}")


# ---- App logic ----

st.set_page_config(page_title="To-Do List", page_icon="✅", layout="centered")

# Initialize session state
if "tasks" not in st.session_state:
    st.session_state.tasks = load_tasks()
if "filter" not in st.session_state:
    st.session_state.filter = "All"

st.title("Simple To-Do List")

with st.sidebar:
    st.header("Filter")
    st.session_state.filter = st.radio(
        "Show",
        options=["All", "Active", "Completed"],
        horizontal=False,
    )
    if st.button("Clear completed"):
        st.session_state.tasks = [t for t in st.session_state.tasks if not t.get("completed")]
        save_tasks(st.session_state.tasks)
        st.rerun()

# Add new task
with st.form("add-task", clear_on_submit=True):
    new_title = st.text_input("Add a task", placeholder="e.g., Buy groceries")
    submitted = st.form_submit_button("Add")
    if submitted and new_title.strip():
        st.session_state.tasks.append({
            "id": time.time_ns(),
            "title": new_title.strip(),
            "completed": False,
        })
        save_tasks(st.session_state.tasks)
        st.rerun()

# Determine tasks to show
if st.session_state.filter == "Active":
    visible_tasks = [t for t in st.session_state.tasks if not t.get("completed")]
elif st.session_state.filter == "Completed":
    visible_tasks = [t for t in st.session_state.tasks if t.get("completed")]
else:
    visible_tasks = list(st.session_state.tasks)

st.subheader(f"Tasks ({len(visible_tasks)}/{len(st.session_state.tasks)})")

if not visible_tasks:
    st.info("No tasks to show. Add one above!")
else:
    changed = False
    for idx, task in enumerate(visible_tasks):
        col1, col2 = st.columns([0.1, 0.9])
        with col1:
            checked = st.checkbox(" ", value=task.get("completed", False), key=f"chk-{task['id']}")
        with col2:
            title = task.get("title", "")
            style = "text-decoration: line-through; color: gray;" if checked else ""
            st.markdown(f"<span style='{style}'>{title}</span>", unsafe_allow_html=True)
            del_clicked = st.button("Delete", key=f"del-{task['id']}")

        # Reflect changes back to session_state.tasks by id
        for i, t in enumerate(st.session_state.tasks):
            if t.get("id") == task.get("id"):
                if t.get("completed") != checked:
                    st.session_state.tasks[i]["completed"] = checked
                    changed = True
                if del_clicked:
                    del st.session_state.tasks[i]
                    changed = True
                break

        if del_clicked:
            # After deletion, avoid operating on stale list
            break

    if changed:
        save_tasks(st.session_state.tasks)
        st.rerun()

# Footer
st.caption("Data is saved locally in tdl-app/tasks.json")
