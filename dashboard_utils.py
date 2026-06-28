import pandas as pd
import scipy.stats as stats
import os
from google import genai

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)

def llm_inference(context_dashboard):
    #Get the API key from environment variables
    

    #Read the context of the problem from problem_code_context.md
    with open("problem_code_context.md", "r") as f:
        context_problem = f.read()
    
    context = context_problem + "\n\n" + context_dashboard + "\n\n" 

    #Read the ending_request.md file and add to the context to generate prompt
    with open("ending_request.md", "r") as f:
        context_request = f.read()

    prompt = context + context_request

    print("\n========== LLM PROMPT ==========\n")
    print(prompt)
    print("\n================================\n", flush=True)

    import time as _time
    max_retries = 3
    for attempt in range(1, max_retries + 1):
        try:
            interaction = client.interactions.create(model="gemini-3.5-flash", input=prompt)
            print("AI INFERENCE DONEEEEE", flush=True)
            return interaction.output_text
        except Exception as e:
            print(f"[Attempt {attempt}/{max_retries}] API error ({type(e).__name__}): {e}", flush=True)
            if attempt == max_retries:
                raise
            _time.sleep(2 ** attempt)  # exponential backoff: 2s, 4s

def perform_statistical_analysis(df, column):
    contingency = pd.crosstab(df[column], df['passed'])
    
    if contingency.shape == (2, 2) and (contingency.values <= 5).any():
        test_name = "Fisher's Exact test"
        stat, p_val = stats.fisher_exact(contingency)
        stat_label = "Odds Ratio"
    else:
        test_name = "Chi-Square test"
        stat, p_val, _, _ = stats.chi2_contingency(contingency)
        stat_label = "χ²"
        
    sig = "statistically significant" if p_val < 0.05 else "not statistically significant"
    
    return test_name, stat_label, stat, p_val, sig

import numpy as np
import statsmodels.api as sm

def train_logistic_regression(df):
    col_friendly_names = {
        'device_Mobile': 'Device (Mobile vs Desktop)',
        'sex_Male': 'Sex (Male vs Female)',
        'days_since_min': 'Date (Days since minimum)'
    }
    # Prepare dummy variables, dropping first to avoid multicollinearity
    X = pd.get_dummies(df[['device', 'sex']], drop_first=True).astype(float)
    
    # Add days since minimum
    X['days_since_min'] = (df['date'] - df['date'].min()).dt.days.astype(float)
    
    y = df['passed'].astype(float)
    
    # Add constant
    X = sm.add_constant(X)
    
    # Fit model
    model = sm.Logit(y, X).fit(disp=0)
    
    # Extract results
    results = []
    for col in X.columns:
        if col == 'const': continue
        coef = model.params[col]
        se = model.bse[col]
        p_val = model.pvalues[col]
        
        odds_ratio = np.exp(coef)
        ci_lower = np.exp(coef - 1.96 * se)
        ci_upper = np.exp(coef + 1.96 * se)
        
        results.append({
            'variable': col_friendly_names[col],
            'odds_ratio': odds_ratio,
            'p_value': p_val,
            'ci_lower': ci_lower,
            'ci_upper': ci_upper
        })
        
    def predict_prob(X_new):
        return model.predict(sm.add_constant(X_new))
        
    # Get linear predictor for plotting
    linear_pred = np.dot(X, model.params)
        
    return predict_prob, results, model, linear_pred, y.values
