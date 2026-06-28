import pandas as pd

DATA_PATH = 'data/'

home_tab = pd.read_csv(DATA_PATH + 'home_page_table.csv') #(90400,2)
search_tab = pd.read_csv(DATA_PATH + 'search_page_table.csv') #(45200,2)
payment1_tab = pd.read_csv(DATA_PATH + 'payment_page_table.csv') #First payment page #(6030,2)
payment2_tab = pd.read_csv(DATA_PATH + 'payment_confirmation_table.csv') #Confirmation Page #(452,2)

user_tab = pd.read_csv(DATA_PATH + 'user_table.csv')#(90400,4)

# Check duplicates by user_id
home_tab_dups = home_tab[home_tab.duplicated(subset=['user_id'], keep=False)]
search_tab_dups = search_tab[search_tab.duplicated(subset=['user_id'], keep=False)]
payment1_tab_dups = payment1_tab[payment1_tab.duplicated(subset=['user_id'], keep=False)]
payment2_tab_dups = payment2_tab[payment2_tab.duplicated(subset=['user_id'], keep=False)]
user_tab_dups = user_tab[user_tab.duplicated(subset=['user_id'], keep=False)]

#Check missing values in each table
home_tab_missing = home_tab.isnull().sum()
search_tab_missing = search_tab.isnull().sum()
payment1_tab_missing = payment1_tab.isnull().sum()
payment2_tab_missing = payment2_tab.isnull().sum()
user_tab_missing = user_tab.isnull().sum()

#No duplicates in the data where found
#No missing values in the data where found


#Print the shape of each table
print("Home tab shape:", home_tab.shape)  # (90400, 2)
print("Search tab shape:", search_tab.shape)  # (45200, 2)
print("Payment1 tab shape:", payment1_tab.shape)  # (6030, 2)
print("Payment2 tab shape:", payment2_tab.shape)  # (452, 2)


#Print the percentage of users that completed each step
print("Home tab percentage:", home_tab.shape[0]/user_tab.shape[0]*100) #100%
print("Search tab percentage:", search_tab.shape[0]/user_tab.shape[0]*100) #50%
print("Payment1 tab percentage:", payment1_tab.shape[0]/user_tab.shape[0]*100) #6.67%
print("Payment2 tab percentage:", payment2_tab.shape[0]/user_tab.shape[0]*100) #0.5%


#Percentage difference w.r.t. the previous step
print("Search tab percentage difference:", (search_tab.shape[0]-home_tab.shape[0])/home_tab.shape[0]*100)
# 50% drop off
print("Payment1 tab percentage difference:", (payment1_tab.shape[0]-search_tab.shape[0])/search_tab.shape[0]*100)
# 86.67% drop off
print("Payment2 tab percentage difference:", (payment2_tab.shape[0]-payment1_tab.shape[0])/payment1_tab.shape[0]*100)
# 92.5% drop off