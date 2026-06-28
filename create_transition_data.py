import pandas as pd

DATA_PATH = 'data/'

home_tab = pd.read_csv(DATA_PATH + 'home_page_table.csv') #(90400,2)
search_tab = pd.read_csv(DATA_PATH + 'search_page_table.csv') #(45200,2)
payment1_tab = pd.read_csv(DATA_PATH + 'payment_page_table.csv') #First payment page #(6030,2)
payment2_tab = pd.read_csv(DATA_PATH + 'payment_confirmation_table.csv') #Confirmation Page #(452,2)

user_tab = pd.read_csv(DATA_PATH + 'user_table.csv')#(90400,4)

# Vectorized — fastest, idiomatic pandas
transition_A = home_tab.copy()
transition_A['passed'] = transition_A['user_id'].isin(search_tab['user_id']).astype(int)

transition_B = search_tab.copy()
transition_B['passed'] = transition_B['user_id'].isin(payment1_tab['user_id']).astype(int)

transition_C = payment1_tab.copy()
transition_C['passed'] = transition_C['user_id'].isin(payment2_tab['user_id']).astype(int)

#Merge transition tables with user_tab
transition_A = pd.merge(transition_A, user_tab, on='user_id', how='left').drop(columns=['page'])
transition_B = pd.merge(transition_B, user_tab, on='user_id', how='left').drop(columns=['page'])
transition_C = pd.merge(transition_C, user_tab, on='user_id', how='left').drop(columns=['page'])

#Add a column called transition that stores Home -> Search for transition_A, Search -> Payment for transition_B, and Payment -> Confirmation for transition_C
transition_A['transition'] = 'Home -> Search'
transition_B['transition'] = 'Search -> Payment'
transition_C['transition'] = 'Payment -> Confirmation'

#Merge transition tables
transition_table = pd.concat([transition_A, transition_B, transition_C], ignore_index=True) 

#print earliest and latest date
print("Earliest date:", transition_table['date'].min())
print("Latest date:", transition_table['date'].max())


#Save the transition table to csv file
#$transition_table.to_csv(DATA_PATH + 'transition_table.csv', index=False)

