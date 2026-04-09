import streamlit as st
import json
from datetime import datetime
import matplotlib.pyplot as plt

# -------------------------------
# PAGE CONFIG
# -------------------------------
st.set_page_config(page_title="Ethical AI System", layout="wide")

# -------------------------------
# PROFESSIONAL UI CSS
# -------------------------------
st.markdown("""
<style>

/* Background */
.stApp {
    background-color: #f5f7fb;
}

/* Main container spacing */
.block-container {
    padding-top: 2rem;
}

/* Buttons */
.stButton > button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    height: 42px;
    font-size: 15px;
    border: none;
}

.stButton > button:hover {
    background-color: #1e40af;
}

/* Inputs */
input {
    border-radius: 6px !important;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: white;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #e5e7eb;
}

/* Expanders */
details {
    background: white;
    border-radius: 10px;
    border: 1px solid #e5e7eb;
    padding: 10px;
}

/* Titles */
h1 {
    color: #111827;
}

h2, h3 {
    color: #374151;
}

/* Text */
label, p, span {
    color: #374151 !important;
}

</style>
""", unsafe_allow_html=True)

# -------------------------------
# SIDEBAR
# -------------------------------
st.sidebar.title("AI System")
page = st.sidebar.radio("Navigation", ["Home", "History", "Analytics"])

# -------------------------------
# HEADER
# -------------------------------
st.markdown("""
<h1>Ethical AI Decision System</h1>
<p style='color: #6b7280;'>
Transparent, fair, and accountable AI decision-making
</p>
""", unsafe_allow_html=True)

# -------------------------------
# AI LOGIC
# -------------------------------
def predict(data):
    trace = []
    score = 0

    if data['income'] > 50000:
        trace.append("High income")
        score += 1
    else:
        trace.append("Low income")

    if data['credit_score'] > 700:
        trace.append("Strong credit score")
        score += 1
    else:
        trace.append("Weak credit score")

    if data['debt'] < 20000:
        trace.append("Low debt")
        score += 1
    else:
        trace.append("High debt")

    decision = "Approved" if score >= 2 else "Rejected"
    confidence = score / 3

    return decision, trace, confidence

# -------------------------------
# SAVE LOG
# -------------------------------
def save_log(data, decision, trace, confidence, risk, bias, feedback):
    log = {
        "input": data,
        "decision": decision,
        "trace": trace,
        "confidence": confidence,
        "risk": risk,
        "bias": bias,
        "feedback": feedback,
        "time": str(datetime.now())
    }

    try:
        with open("logs.json", "r") as f:
            logs = json.load(f)
    except:
        logs = []

    logs.append(log)

    with open("logs.json", "w") as f:
        json.dump(logs, f, indent=4)

# -------------------------------
# HOME
# -------------------------------
if page == "Home":

    st.subheader("Enter Applicant Details")

    col1, col2, col3 = st.columns(3)

    with col1:
        income = st.number_input("Income", min_value=0)

    with col2:
        credit = st.number_input("Credit Score", min_value=0)

    with col3:
        debt = st.number_input("Debt", min_value=0)

    st.info("Privacy Notice: Data is used only for analysis and not stored externally.")

    if st.button("Evaluate Decision"):

        data = {
            "income": income,
            "credit_score": credit,
            "debt": debt
        }

        decision, trace, confidence = predict(data)

        # Risk
        if confidence >= 0.66:
            risk = "Low"
        elif confidence >= 0.33:
            risk = "Medium"
        else:
            risk = "High"

        # Bias
        bias = "Potential bias detected" if income < 20000 else "No bias detected"

        feedback = st.selectbox("Was this decision correct?", ["Yes", "No"])

        save_log(data, decision, trace, confidence, risk, bias, feedback)

        st.markdown("---")

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Decision", decision)
        col2.metric("Confidence", round(confidence, 2))
        col3.metric("Risk", risk)
        col4.metric("Audit Score", int(confidence * 100))

        st.progress(int(confidence * 100))

        st.subheader("Reasoning")
        for t in trace:
            st.write("-", t)

        st.subheader("Bias Check")
        st.warning(bias)

        if decision == "Rejected":
            st.subheader("Suggestion")
            st.info("Improve credit score or reduce debt.")

# -------------------------------
# HISTORY
# -------------------------------
elif page == "History":

    st.subheader("Decision Audit Trail")

    try:
        with open("logs.json", "r") as f:
            logs = json.load(f)

        for i, log in enumerate(logs[::-1], 1):

            decision_text = "APPROVED" if log["decision"] == "Approved" else "REJECTED"

            statement = f"""
On {log['time']}, an applicant with income {log['input']['income']}, 
credit score {log['input']['credit_score']}, and debt {log['input']['debt']} 
was evaluated.

The application was {decision_text} with {round(log['confidence']*100,1)}% confidence.

Risk level: {log['risk']}. Bias status: {log['bias']}.
"""

            with st.expander(f"Record {i} - {decision_text}"):
                st.write(statement)

    except:
        st.info("No records available")

# -------------------------------
# ANALYTICS
# -------------------------------
elif page == "Analytics":

    st.subheader("Analytics Dashboard")

    try:
        with open("logs.json", "r") as f:
            logs = json.load(f)

        if len(logs) == 0:
            st.warning("No data available")
        else:
            approvals = sum(1 for log in logs if log["decision"] == "Approved")
            rejections = len(logs) - approvals

            confidences = [log["confidence"] * 100 for log in logs]

            # Line chart
            st.subheader("Confidence Trend")

            fig1, ax1 = plt.subplots()
            ax1.plot(confidences, marker='o')
            ax1.set_xlabel("Records")
            ax1.set_ylabel("Confidence (%)")
            st.pyplot(fig1)

            # Bar chart
            st.subheader("Risk Distribution")

            labels = ["Low", "Medium", "High"]
            values = [
                sum(1 for log in logs if log["risk"]=="Low"),
                sum(1 for log in logs if log["risk"]=="Medium"),
                sum(1 for log in logs if log["risk"]=="High")
            ]

            fig2, ax2 = plt.subplots()
            ax2.bar(labels, values)
            st.pyplot(fig2)

            # Pie chart
            st.subheader("Decision Distribution")

            fig3, ax3 = plt.subplots()
            ax3.pie([approvals, rejections],
                    labels=["Approved", "Rejected"],
                    autopct='%1.1f%%')
            st.pyplot(fig3)

    except:
        st.warning("No data available")