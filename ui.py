import time
import requests
import streamlit as st

API = "http://127.0.0.1:8000"

st.title("Research Agent")

if "thread_id" not in st.session_state:
    st.session_state.thread_id = None
    st.session_state.result = None


def wait_for(job_id):
    with st.spinner("Agents are working..."):
        while True:
            data = requests.get(f"{API}/jobs/{job_id}").json()
            if data.get("status", "error") != "running":
                return data
            time.sleep(3)


task = st.text_input("What should I research?")
if st.button("Start") and task:
    r = requests.post(f"{API}/tasks", json={"task": task}).json()
    st.session_state.thread_id = r["thread_id"]
    st.session_state.result = wait_for(r["job_id"])

result = st.session_state.result
if result:
    st.markdown(result.get("report", ""))

    if result["status"] == "waiting":
        feedback = st.text_input("Feedback for a rewrite (optional)")
        col1, col2 = st.columns(2)
        answer = None
        if col1.button("Approve"):
            answer = "approve"
        if col2.button("Rewrite") and feedback:
            answer = feedback
        if answer:
            r = requests.post(
                f"{API}/tasks/{st.session_state.thread_id}/answer",
                json={"answer": answer},
            ).json()
            st.session_state.result = wait_for(r["job_id"])
            st.rerun()
    elif result["status"] == "done":
        st.success("Approved and saved to memory.")
    else:
        st.error("Something went wrong. Check the worker terminal.")