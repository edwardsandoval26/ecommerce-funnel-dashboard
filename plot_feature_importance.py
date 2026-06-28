import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from imblearn.over_sampling import SMOTE
import os

def main():
    # Ensure plots directory exists
    os.makedirs('plots', exist_ok=True)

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

    def plot_importances(base_users, target_users, step_name, safe_step_name):
        df = user_encoded[user_encoded['user_id'].isin(base_users)].copy()
        df['target'] = df['user_id'].isin(target_users).astype(int)
        
        X = df.drop(columns=['user_id', 'target'])
        y = df['target']
        feature_names = X.columns
        
        print(f"Training on full dataset for {step_name}...")
        
        # 1. Random Forest (Class Weight='balanced') on full data
        rf_weighted = RandomForestClassifier(class_weight='balanced', random_state=42)
        rf_weighted.fit(X, y)
        rf_importances = rf_weighted.feature_importances_
        
        # Plot RF
        plt.figure(figsize=(10, 6))
        sns.barplot(x=rf_importances, y=feature_names)
        plt.title(f'Random Forest (Balanced) Feature Importance: {step_name}')
        plt.xlabel('Importance')
        plt.tight_layout()
        plt.savefig(f'plots/rf_importance_{safe_step_name}.png')
        plt.close()

        # 2. Gradient Boosting (SMOTE) on full data
        if sum(y == 1) > 5:
            smote = SMOTE(random_state=42)
            X_sm, y_sm = smote.fit_resample(X, y)
            gb_smote = GradientBoostingClassifier(random_state=42)
            gb_smote.fit(X_sm, y_sm)
            gb_importances = gb_smote.feature_importances_
            
            # Plot GB
            plt.figure(figsize=(10, 6))
            sns.barplot(x=gb_importances, y=feature_names)
            plt.title(f'Gradient Boosting (SMOTE) Feature Importance: {step_name}')
            plt.xlabel('Importance')
            plt.tight_layout()
            plt.savefig(f'plots/gb_importance_{safe_step_name}.png')
            plt.close()

    # Generate plots for all transitions
    plot_importances(home_users, search_users, "Home -> Search", "home_search")
    plot_importances(search_users, payment1_users, "Search -> Payment", "search_payment")
    plot_importances(payment1_users, payment2_users, "Payment -> Confirmation", "payment_confirmation")
    
    print("\nAll feature importance plots have been successfully generated and saved to the 'plots' directory.")

if __name__ == "__main__":
    main()
