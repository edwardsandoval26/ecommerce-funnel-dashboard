import streamlit as st
import pandas as pd
import plotly.express as px
import scipy.stats as stats

st.set_page_config(layout="wide")

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        st.title("Login")
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Login")
            
            if submit:
                if username == "edwardtest" and password == "edwardtest":
                    st.session_state.authenticated = True
                    st.rerun()
                else:
                    st.error("Invalid credentials")
    st.stop()

# ── Context accumulator ──────────────────────────────────────────────────────
# Each dashboard section appends descriptive text to this list.
# At the end, we join them into a single LLM-ready context string.
ctx_parts: list[str] = []

@st.cache_data
def load_data():
    return pd.read_csv('data/transition_table.csv', parse_dates=['date'])

df = load_data()

st.title("User Transition Dashboard")

# ═══════════════════════════════════════════════════════════════════════════════
# 1. FILTERS
# ═══════════════════════════════════════════════════════════════════════════════
col1, col2, col3 = st.columns([2, 1, 2])
with col1:
    transitions = df['transition'].unique()
    selected_transition = st.selectbox("Select Transition", options=transitions)

with col3:
    min_date = df['date'].min()
    max_date = df['date'].max()
    total_duration = max_date - min_date
    one_third = total_duration / 3
    
    date_option = st.selectbox(
        "Predefined time windows", 
        options=["Custom range", "Full dataset", "First 1/3", "Second 1/3", "Last 1/3"]
    )
    
    if date_option == "First 1/3":
        default_start = min_date
        default_end = min_date + one_third
    elif date_option == "Second 1/3":
        default_start = min_date + one_third
        default_end = min_date + 2 * one_third
    elif date_option == "Last 1/3":
        default_start = min_date + 2 * one_third
        default_end = max_date
    else:
        default_start = min_date
        default_end = max_date

    date_interval = st.date_input("Custom date range", value=(default_start, default_end))

# Filter data
if len(date_interval) == 2:
    start_date, end_date = date_interval
    start_date = pd.to_datetime(start_date)
    end_date = pd.to_datetime(end_date)
else:
    start_date = pd.to_datetime(default_start)
    end_date = pd.to_datetime(default_end)

filtered_df = df[(df['transition'] == selected_transition) & (df['date'] >= start_date) & (df['date'] <= end_date)]

passed_0 = filtered_df[filtered_df['passed'] == 0]
passed_1 = filtered_df[filtered_df['passed'] == 1]

# ── Context: Filters ─────────────────────────────────────────────────────────
total_count = len(filtered_df)
dropoff_count = len(passed_0)
conversion_count = len(passed_1)
dropoff_pct = (dropoff_count / total_count) * 100 if total_count > 0 else 0
conversion_pct = (conversion_count / total_count) * 100 if total_count > 0 else 0

# Calculate overall conversion rate in the timeframe
df_time = df[(df['date'] >= start_date) & (df['date'] <= end_date)]
total_starts = len(df_time[df_time['transition'] == 'Home -> Search'])
total_conversions = len(df_time[(df_time['transition'] == 'Payment -> Confirmation') & (df_time['passed'] == 1)])
overall_conversion_pct = (total_conversions / total_starts) * 100 if total_starts > 0 else 0

ctx_filters = (
    f"The dashboard is currently filtering by the transition \"{selected_transition}\" "
    f"with the time-window preset \"{date_option}\" and a date range from "
    f"{start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}. "
    f"The total dataset spans from {min_date.strftime('%Y-%m-%d')} to {max_date.strftime('%Y-%m-%d')} "
    f"and contains {len(df):,} records across {len(df['transition'].unique())} transitions.\n"
    f"After applying the filters, {total_count:,} records remain: "
    f"{dropoff_count:,} drop-offs ({dropoff_pct:.2f}%) and "
    f"{conversion_count:,} conversions ({conversion_pct:.2f}%).\n"
    f"Overall conversion rate for this timeframe is {overall_conversion_pct:.2f}%."
)
ctx_parts.append(ctx_filters)

import time
with col2:
    dropoff_placeholder = st.empty()
    conv_placeholder = st.empty()
    
    # Animate metrics from 0 to the calculated percentage
    steps = 40
    for i in range(1, steps + 1):
        curr_drop = dropoff_pct * (i / steps)
        curr_conv = overall_conversion_pct * (i / steps)
        dropoff_placeholder.metric("Drop-off Rate at stage", f"-{curr_drop:.2f}%")
        conv_placeholder.metric("Complete Funnel Conv. Rate at time window", f"{curr_conv:.2f}%")
        time.sleep(0.05)

# ═══════════════════════════════════════════════════════════════════════════════
# 2. BAR PLOTS — Distribution charts
# ═══════════════════════════════════════════════════════════════════════════════

def _describe_distribution(df_subset, label):
    """Return a context string describing device & sex distribution."""
    if df_subset.empty:
        return f"The {label} group has no data to display."

    lines = [f"The {label} bar chart shows the Device and Sex distributions for {len(df_subset):,} users."]

    # Device
    dev_counts = df_subset['device'].value_counts()
    dev_total = dev_counts.sum()
    dev_parts = []
    for device_name, count in dev_counts.items():
        pct = (count / dev_total) * 100
        dev_parts.append(f"{device_name} {pct:.1f}% ({count:,} users)")
    lines.append(f"  Device breakdown: {', '.join(dev_parts)}.")

    # Sex
    sex_counts = df_subset['sex'].value_counts()
    sex_total = sex_counts.sum()
    sex_parts = []
    for sex_name, count in sex_counts.items():
        pct = (count / sex_total) * 100
        sex_parts.append(f"{sex_name} {pct:.1f}% ({count:,} users)")
    lines.append(f"  Sex breakdown: {', '.join(sex_parts)}.")

    return '\n'.join(lines)


def create_combined_stacked_bar(df_subset, title):
    if df_subset.empty:
        return px.bar(title=f"No data for {title}")
    
    # Process Device
    dev_counts = df_subset['device'].value_counts().reset_index()
    dev_counts.columns = ['Subtype', 'Count']
    dev_counts['Percentage'] = (dev_counts['Count'] / dev_counts['Count'].sum()) * 100
    dev_counts['Category'] = 'Device'
    
    # Process Sex
    sex_counts = df_subset['sex'].value_counts().reset_index()
    sex_counts.columns = ['Subtype', 'Count']
    sex_counts['Percentage'] = (sex_counts['Count'] / sex_counts['Count'].sum()) * 100
    sex_counts['Category'] = 'Sex'
    
    # Combine
    combined = pd.concat([dev_counts, sex_counts], ignore_index=True)
    
    fig = px.bar(
        combined, 
        x='Category', 
        y='Percentage', 
        color='Subtype',
        text='Count',
        title=title,
        labels={'Percentage': 'Percentage (%)', 'Category': ''}
    )
    
    fig.update_layout(barmode='stack')
    fig.update_traces(textposition='inside', texttemplate='%{text}')
    return fig

st.markdown("---")

col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Drop-off distribution")
    if not passed_0.empty:
        fig_0 = create_combined_stacked_bar(passed_0, 'Device & Sex Distribution')
        st.plotly_chart(fig_0, use_container_width=True, key='plot_passed_0')
    else:
        st.info("No data available for Passed == 0.")

with col_right:
    st.subheader("Conversion distribution")
    if not passed_1.empty:
        fig_1 = create_combined_stacked_bar(passed_1, 'Device & Sex Distribution')
        st.plotly_chart(fig_1, use_container_width=True, key='plot_passed_1')
    else:
        st.info("No data available for Passed == 1.")

# ── Context: Bar plots ───────────────────────────────────────────────────────
ctx_dropoff_dist = _describe_distribution(passed_0, "drop-off (passed=0)")
ctx_conversion_dist = _describe_distribution(passed_1, "conversion (passed=1)")
ctx_parts.append(ctx_dropoff_dist)
ctx_parts.append(ctx_conversion_dist)

# ═══════════════════════════════════════════════════════════════════════════════
# 3. STATISTICAL ANALYSIS & LOGISTIC REGRESSION
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("---")

import dashboard_utils as utils
import importlib
importlib.reload(utils)
st.subheader("Statistical Information")

col_stat, col_logreg = st.columns([2, 1])

ctx_stat = ""
ctx_logreg = ""

with col_stat:
    if not filtered_df.empty and filtered_df['passed'].nunique() > 1:
        test_dev, stat_label_dev, stat_dev, p_dev, sig_dev = utils.perform_statistical_analysis(filtered_df, 'device')
        test_sex, stat_label_sex, stat_sex, p_sex, sig_sex = utils.perform_statistical_analysis(filtered_df, 'sex')
        
        st.write("#### Chi-Square test ")
        st.write(f"**Device × Outcome:** The {test_dev} of independence between device type and outcome (drop-off vs conversion) yields {stat_label_dev} = **{stat_dev:.2f}**, p-value = **{p_dev:.4e}**. The association is **{sig_dev}** at α = 0.05.")
        st.write(f"**Sex × Outcome:** The {test_sex} of independence between sex and outcome (drop-off vs conversion) yields {stat_label_sex} = **{stat_sex:.2f}**, p-value = **{p_sex:.4e}**. The association is **{sig_sex}** at α = 0.05.")

        # ── Context: Statistical tests ────────────────────────────────────────
        ctx_stat = (
            f"Statistical tests were performed on the filtered data.\n"
            f"  Device × Outcome: A {test_dev} was applied. "
            f"{stat_label_dev} = {stat_dev:.4f}, p-value = {p_dev:.4e}. "
            f"The result is {sig_dev} at α = 0.05.\n"
            f"  Sex × Outcome: A {test_sex} was applied. "
            f"{stat_label_sex} = {stat_sex:.4f}, p-value = {p_sex:.4e}. "
            f"The result is {sig_sex} at α = 0.05."
        )
    else:
        ctx_stat = "Not enough data to perform statistical tests (either empty dataset or only one outcome class present)."
        st.write("Not enough data to perform statistical tests.")

with col_logreg:
    if not filtered_df.empty and filtered_df['passed'].nunique() > 1:
        st.write("#### Logistic Regression")
        try:
            import numpy as np
            import plotly.graph_objects as go
            
            predict_func, logreg_results, model, linear_pred, y_actual = utils.train_logistic_regression(filtered_df)
            
            # Display results
            logreg_lines = ["A logistic regression model was fitted with the following coefficients:"]
            for res in logreg_results:
                st.write(f"**{res['variable']}**: OR = {res['odds_ratio']:.2f} (95% CI: {res['ci_lower']:.2f}-{res['ci_upper']:.2f}), p = {res['p_value']:.4f}")
                
                # Interpret direction
                if res['odds_ratio'] > 1:
                    direction = "increases"
                    magnitude = f"{(res['odds_ratio'] - 1) * 100:.1f}% higher"
                else:
                    direction = "decreases"
                    magnitude = f"{(1 - res['odds_ratio']) * 100:.1f}% lower"
                sig_label = "statistically significant" if res['p_value'] < 0.05 else "not statistically significant"

                logreg_lines.append(
                    f"  {res['variable']}: Odds Ratio = {res['odds_ratio']:.4f} "
                    f"(95% CI: {res['ci_lower']:.4f}–{res['ci_upper']:.4f}), "
                    f"p-value = {res['p_value']:.4e}. "
                    f"This {direction} the odds of conversion, meaning the odds are {magnitude}. "
                    f"The effect is {sig_label}."
                )
            ctx_logreg = '\n'.join(logreg_lines)
                
        except Exception as e:
            ctx_logreg = f"Logistic regression could not be fitted. Error: {e}"
            st.error(f"Could not train Logistic Regression. (Did you install statsmodels? Error: {e})")
    else:
        ctx_logreg = "Not enough data to fit a logistic regression model."

ctx_parts.append(ctx_stat)
ctx_parts.append(ctx_logreg)

# ═══════════════════════════════════════════════════════════════════════════════
# 4. ASSEMBLED LLM CONTEXT
# ═══════════════════════════════════════════════════════════════════════════════
llm_context = (
    "=== DASHBOARD INSTANCE CONTEXT ===\n\n"
    "--- ACTIVE FILTERS ---\n"
    f"{ctx_filters}\n\n"
    "--- DROP-OFF DISTRIBUTION (Bar Chart 1) ---\n"
    f"{ctx_dropoff_dist}\n\n"
    "--- CONVERSION DISTRIBUTION (Bar Chart 2) ---\n"
    f"{ctx_conversion_dist}\n\n"
    "--- STATISTICAL TESTS ---\n"
    f"{ctx_stat}\n\n"
    "--- LOGISTIC REGRESSION ---\n"
    f"{ctx_logreg}\n\n"
    "=== END OF DASHBOARD INSTANCE CONTEXT ==="
)

# Persist in session state so other modules / callbacks can access it
st.session_state['llm_context'] = llm_context

st.markdown("---")
st.subheader("AI analysis")

if st.button("AI Insigths"):
    with st.spinner("Thinking..."):
        try:
            analysis_result = utils.llm_inference(llm_context)
            
            def stream_text(text):
                import time
                for word in text.split(" "):
                    yield word + " "
                    time.sleep(0.05)
                    
            st.write_stream(stream_text(analysis_result))
        except Exception as e:
            st.error(f"Failed to generate AI insights: {e}")

