# Case Study: Data Analysis

You are looking at data from an e-commerce website. The site is very simple and has just 4 pages:

1. The first page is the **home page**. When you come to the site for the first time, you can only land on the home page as a first page.

2. From the home page, the user can perform a search and land on the **search page**, the transition from the previous page is called Home -> Search in the DashBoard made.

3. From the search page, if the user clicks on a product, she will get to the **payment page**, where she is asked to provide payment information in order to buy that product. The transition from the previous page is called Search -> Payment in the DashBoard made.

4. If she does decide to buy, she ends up on the **confirmation page**.The transition from the previous page is called Payment -> Confirmation in the DashBoard made.

The company CEO isn't very happy with the volume of sales and, especially, of sales coming from new users.Therefore, she asked you to investigate whether there is something wrong in the conversion funnel or, in general, if you could suggest how conversion rate can be improved.


Initially you had access to the following files:

1. `Home_page_table.csv` - information on who landed on the home page.
2. `Search_page_table.csv` - information on who landed on the search page.
3. `Payment_page_table.csv` - information on who landed on the payment page.
4. `Payment_confirmation_table.csv` - information on who landed on the confirmation page.
5. `User_table.csv` - information about users.

But for the dashboard purpose you made a transition_table.csv file that contains the following information:
1. `transition` - the transition between pages.
2. `passed` - whether the transition was successful.
3. `date` - the date of the transition.
4. `device` - the device used for the transition (Mobile/Desktop).
5. `sex` - the gender of the user making the transition (Male/Female).   
6. `user_id` - the id of the user making the transition.

The dashboard being displayed context is the following one:
