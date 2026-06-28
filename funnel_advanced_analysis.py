import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import classification_report, accuracy_score, precision_score, recall_score
from imblearn.over_sampling import SMOTE

def evaluate_model(model_name, y_test, y_pred):
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)
    
    print(f"--- Model: {model_name} ---")
    print(f"Accuracy:  {acc:.4f} | Precision: {prec:.4f} | Recall: {rec:.4f}")
    print("Classification Report:")
    print(classification_report(y_test, y_pred, zero_division=0))
    print("\n")

def main():
    # 1. Load data
    DATA_PATH = 'data/'
    user_tab = pd.read_csv(DATA_PATH + 'user_table.csv')
    home_tab = pd.read_csv(DATA_PATH + 'home_page_table.csv')
    search_tab = pd.read_csv(DATA_PATH + 'search_page_table.csv')
    payment1_tab = pd.read_csv(DATA_PATH + 'payment_page_table.csv')
    payment2_tab = pd.read_csv(DATA_PATH + 'payment_confirmation_table.csv')

    # 2. Feature Engineering
    user_tab['date'] = pd.to_datetime(user_tab['date'])
    min_date = user_tab['date'].min()
    user_tab['days_since_min'] = (user_tab['date'] - min_date).dt.days

    user_encoded = pd.get_dummies(user_tab, columns=['device', 'sex'], drop_first=True)
    user_encoded = user_encoded.drop(columns=['date'])

    home_users = home_tab['user_id'].unique()
    search_users = search_tab['user_id'].unique()
    payment1_users = payment1_tab['user_id'].unique()
    payment2_users = payment2_tab['user_id'].unique()

    def build_models_for_transition(base_users, target_users, step_name):
        df = user_encoded[user_encoded['user_id'].isin(base_users)].copy()
        df['target'] = df['user_id'].isin(target_users).astype(int)
        
        X = df.drop(columns=['user_id', 'target'])
        y = df['target']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)
        
        print(f"==========================================")
        print(f"=== Transition: {step_name} ===")
        print(f"==========================================")
        print(f"Dataset Size: {len(df)} users")
        print(f"Class Distribution:\n{y.value_counts(normalize=True).to_string()}\n")
        
        # 1. Random Forest with Class Weights
        rf_weighted = RandomForestClassifier(class_weight='balanced', random_state=42)
        rf_weighted.fit(X_train, y_train)
        y_pred_rfw = rf_weighted.predict(X_test)
        evaluate_model("Random Forest (Class Weight='balanced')", y_test, y_pred_rfw)
        
        # Apply SMOTE to the training data
        # Check if we have enough samples for SMOTE (default k_neighbors=5, need at least 6 samples in minority class)
        if sum(y_train == 1) > 5:
            smote = SMOTE(random_state=42)
            X_train_sm, y_train_sm = smote.fit_resample(X_train, y_train)
            
            # 2. Random Forest with SMOTE
            rf_smote = RandomForestClassifier(random_state=42)
            rf_smote.fit(X_train_sm, y_train_sm)
            y_pred_rfs = rf_smote.predict(X_test)
            evaluate_model("Random Forest (with SMOTE)", y_test, y_pred_rfs)
            
            # 3. Gradient Boosting with SMOTE
            gb_smote = GradientBoostingClassifier(random_state=42)
            gb_smote.fit(X_train_sm, y_train_sm)
            y_pred_gbs = gb_smote.predict(X_test)
            evaluate_model("Gradient Boosting (with SMOTE)", y_test, y_pred_gbs)
        else:
            print("Not enough minority class samples in training set for SMOTE.\n")

    # 3. Model Training & Evaluation per transition
    build_models_for_transition(home_users, search_users, "Home -> Search")
    build_models_for_transition(search_users, payment1_users, "Search -> Payment")
    build_models_for_transition(payment1_users, payment2_users, "Payment -> Confirmation")

if __name__ == "__main__":
    main()
