import pandas as pd
import matplotlib.pyplot as plt

#importing Customers dataset
customer_df=pd.read_csv('data/olist_customers_dataset.csv')
print(customer_df.head())

#getting basic info about the dataset
print(customer_df.info())

#changing the data type of customer_zip_code_prefix to string and filling missing values with 0
customer_df['customer_zip_code_prefix']=customer_df['customer_zip_code_prefix'].fillna(0).astype(str).str.zfill(5)
print(customer_df['customer_zip_code_prefix'].head(10))
print(customer_df['customer_zip_code_prefix'].dtype)

#cleaning the customer_city column by converting to title case and stripping whitespace
customer_df['customer_city'] = customer_df['customer_city'].str.title().str.strip()
print(customer_df['customer_city'])

#checking for duplicates in the dataset
print(customer_df.duplicated().sum())


#importing Orders dataset
orders_df=pd.read_csv('data/olist_orders_dataset.csv')
print(orders_df.head())

#getting basic info about the dataset
print(orders_df.info())

#converting date columns to datetime format
orders_df['order_approved_at']=pd.to_datetime(orders_df['order_approved_at'])
orders_df['order_delivered_customer_date']=pd.to_datetime(orders_df['order_delivered_customer_date'])
orders_df['order_estimated_delivery_date']=pd.to_datetime(orders_df['order_estimated_delivery_date'])
orders_df['order_purchase_timestamp']=pd.to_datetime(orders_df['order_purchase_timestamp'])
orders_df['order_delivered_carrier_date']=pd.to_datetime(orders_df['order_delivered_carrier_date'])

print(orders_df.info())

#checking for missing values in the dataset
print(orders_df.isnull().sum())

# checking for duplicate order_id values
print(orders_df['order_id'].duplicated().sum())

# checking for unique order_id values
print(orders_df['order_id'].nunique())

sellers_df=pd.read_csv('data/olist_sellers_dataset.csv')
print(sellers_df.head())
print(sellers_df.info())

# fixing the zip code
sellers_df['seller_zip_code_prefix']=sellers_df['seller_zip_code_prefix'].fillna(0).astype(str).str.zfill(5)
print(sellers_df['seller_zip_code_prefix'].head(10))
print(sellers_df['seller_zip_code_prefix'].dtype)

# fixing the city 
sellers_df['seller_city'] = sellers_df['seller_city'].str.title().str.strip()
print(sellers_df['seller_city'].head())

#import order_items dataset
order_items_df=pd.read_csv('data/olist_order_items_dataset.csv')
print(order_items_df.head())
#getting basic info about the dataset
print(order_items_df.info())

#converting date columns to datetime format
order_items_df['shipping_limit_date']=pd.to_datetime(order_items_df['shipping_limit_date'])
print(order_items_df.info())

#checking for missing values in the dataset
print(order_items_df.isnull().sum())        

#importing products dataset
products_df=pd.read_csv('data/olist_products_dataset.csv')     
print(products_df.head())

#getting basic info about the dataset
print(products_df.info())   

#checking for missing values in the dataset
print(products_df.isnull().sum())

#cleaning the product_category_name column by converting to title case and filling missing values with 'Unknown'

products_df['product_category_name']=products_df['product_category_name'].str.title()

products_df['product_category_name']=products_df['product_category_name'].fillna('Unknown')
products_df['product_category_name'].isnull().sum()
products_df = products_df.rename(columns={'product_name_lenght': 'product_name_length','product_description_lenght': 'product_description_length'
})

#checking for non matching seller id in order items table and seller table
invalid_sellers = order_items_df[
    ~order_items_df['seller_id'].isin(sellers_df['seller_id'])
]

print("Invalid Sellers",invalid_sellers)

#fixing the non matching seller id in order items table
order_items_df = order_items_df[
    order_items_df['seller_id'].isin(sellers_df['seller_id'])
]
print(order_items_df.value_counts())
print("#########################################################")
print(order_items_df.info())


#checking for negative or zero price values in the order_items dataset
print((order_items_df['price']<=0).value_counts())

#checking for negative or zero freight value in the order_items dataset
print((order_items_df['freight_value']<=0).value_counts())

#checking null values in delivery date columns in orders dataset
print(orders_df['order_delivered_customer_date'].isnull().sum())

#combining orders and order_items datasets to analyze delivery times
orders_items_merged=pd.merge(orders_df,order_items_df,on='order_id',how='inner')
print(orders_items_merged.head())

#combining the merged dataset with products dataset to analyze product categories
full_merged_df=pd.merge(orders_items_merged,products_df,on='product_id',how='inner')
print(full_merged_df.head())

#analyzing which product categories have the highest profit after calculating profit as price minus freight value
full_merged_df['profit']=full_merged_df['price']-full_merged_df['freight_value']
category_profit=full_merged_df.groupby('product_category_name')['profit'].sum().sort_values(ascending=False)
print(category_profit)     

#visualizing the top 10 most profitable product categories using a bar chart
top_categories=category_profit.head(10)        
plt.figure(figsize=(10,6))
plt.bar(top_categories.index, top_categories.values,color='skyblue')
plt.xlabel('Product Category')
plt.ylabel('Total Profit')
plt.title('Top 10 Most Profitable Product Categories')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.show()

# analyzing delivery times by calculating the difference between order_delivered_customer_date and order_purchase_timestamp
full_merged_df['delivery_time']=(full_merged_df['order_delivered_customer_date']-full_merged_df['order_purchase_timestamp']).dt.days
average_delivery_time=full_merged_df['delivery_time'].mean()        
print(f"Average Delivery Time: {average_delivery_time:.2f} days")

# combine the merged dataset with customers dataset to analyze customer locations
full_merged_customers_df=pd.merge(full_merged_df,customer_df,on='customer_id',how='inner')
print(full_merged_customers_df.head())

# analyzing delivery delays by calculating the difference between order_estimated_delivery_date and order_delivered_customer_date by customer state
full_merged_customers_df['delivery_delay']=(full_merged_customers_df['order_estimated_delivery_date']-full_merged_customers_df['order_delivered_customer_date']).dt.days
state_delivery_delay=full_merged_customers_df.groupby('customer_state')['delivery_delay'].mean().sort_values(ascending=False)
print(state_delivery_delay) 

#visualizing the average delivery delay by customer state using a bar chart
plt.figure(figsize=(12,6))      
plt.bar(state_delivery_delay.index, state_delivery_delay.values,color='salmon')
plt.xlabel('Customer State')            
plt.ylabel('Average Delivery Delay (days)')
plt.title('Average Delivery Delay by Customer State')       
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.show()  





#analyzing which months have the highest sales by extracting the month from order_purchase_timestamp and grouping by month
order_month=full_merged_customers_df.groupby(full_merged_customers_df['order_purchase_timestamp'].dt.month)['order_id'].count()
print(order_month)

#visualizing the number of orders by month using a line chart
plt.figure(figsize=(10,6))     
plt.plot(order_month.index, order_month.values, marker='o', linestyle='-', color='green')
plt.xlabel('Month')         
plt.ylabel('Number of Orders')
plt.title('Number of Orders by Month')  
plt.xticks(order_month.index)
plt.grid()  
plt.tight_layout()
plt.show()  

# importing reviews dataset
reviews_df=pd.read_csv('data/olist_order_reviews_dataset.csv')
print(reviews_df.head())
#getting basic info about the dataset
print(reviews_df.info())    
#changing review date to datetime format
reviews_df['review_creation_date']=pd.to_datetime(reviews_df['review_creation_date'])   
reviews_df['review_answer_timestamp']=pd.to_datetime(reviews_df['review_answer_timestamp'])
print(reviews_df.info())    



#Loading order_payments table
order_payments_df=pd.read_csv('data/olist_order_payments_dataset.csv')
print(order_payments_df.head())

#getting inormation of order payments table
print(order_payments_df.info())

#combining reviews dataset with the full merged customers dataset to analyze review scores by product category
full_reviews_merged_df=pd.merge(full_merged_customers_df,reviews_df,on='order_id',how='inner')
print(full_reviews_merged_df.head())  


reviews_df['review_score'].value_counts()
reviews_df['review_score'].value_counts().sort_index().plot(kind='bar', color='orange')
plt.xlabel('Review Score')
plt.ylabel('Count')
plt.title('Distribution of Review Scores')
plt.xticks(rotation=0)      
plt.tight_layout()
plt.show()  

#review scores distribution





#automating the data transfer like pushing the cleaned data to mysql database

from sqlalchemy import create_engine
from sqlalchemy import text
from sqlalchemy import VARCHAR
from sqlalchemy import DateTime
from sqlalchemy import DECIMAL
from sqlalchemy import Integer

user = 'root' # <- update to your user (same as mysql workbench)
password = 'Kowsi#13' # <- update to your password (same as mysql workbench)
db = 'oilst_intelligence' # <- update the db name 
host = 'localhost' # localhost or 127.0.0.1
port = '3306' # <- default port

url = f'mysql+mysqlconnector://{user}:{password}@{host}:{port}/{db}'

engine = create_engine(url)

with engine.connect() as conn:
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 0;"))
    conn.execute(text("DROP TABLE IF EXISTS order_items;"))
    conn.execute(text("DROP TABLE IF EXISTS orders;"))
    conn.execute(text("DROP TABLE IF EXISTS products;"))
    conn.execute(text("DROP TABLE IF EXISTS customers;"))
    conn.execute(text("DROP TABLE IF EXISTS reviews;"))
    conn.execute(text("DROP TABLE IF EXISTS sellers;"))
    conn.execute(text("DROP TABLE IF EXISTS order_payments;"))
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))



    conn.execute(text("""
        CREATE TABLE customers (
        customer_id VARCHAR(50) PRIMARY KEY,
        customer_unique_id VARCHAR(50),
        customer_zip_code_prefix VARCHAR(5),
        customer_city VARCHAR(50),
        customer_state VARCHAR(2));"""))

    conn.execute(text("""
        CREATE TABLE products (
        product_id VARCHAR(50) PRIMARY KEY,
        product_category_name VARCHAR(100),
        product_name_length INT,
        product_description_length INT,
        product_photos_qty INT,
        product_weight_g INT,
        product_length_cm INT,
        product_height_cm INT,
        product_width_cm INT);"""))

    conn.execute(text("""
        CREATE TABLE orders (
        order_id VARCHAR(50) PRIMARY KEY,
        customer_id VARCHAR(50),
        order_status VARCHAR(20),
        order_purchase_timestamp DATETIME,
        order_approved_at DATETIME,
        order_delivered_carrier_date DATETIME,
        order_delivered_customer_date DATETIME,
        order_estimated_delivery_date DATETIME,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id));"""))
    

    conn.execute(text("""
        CREATE TABLE sellers (
        seller_id VARCHAR(50) PRIMARY KEY,
        seller_zip_code_prefix VARCHAR(5),
        seller_city VARCHAR(50),
        seller_state VARCHAR(2));"""))

    conn.execute(text("""
        CREATE TABLE order_items (
        order_id VARCHAR(50),
        order_item_id INT,
        product_id VARCHAR(50),
        seller_id VARCHAR(50),
        shipping_limit_date DATETIME,
        price DECIMAL(10,2),
        freight_value DECIMAL(10,2),
        PRIMARY KEY (order_id, order_item_id),
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id),
        FOREIGN KEY (seller_id) REFERENCES sellers(seller_id));"""))

    conn.execute(text("""
        CREATE TABLE reviews (
        review_id VARCHAR(50),
        order_id VARCHAR(50),
        review_score INT,
        review_comment_title VARCHAR(100),
        review_comment_message VARCHAR(1000),
        review_creation_date DATETIME,
        review_answer_timestamp DATETIME,
        FOREIGN KEY (order_id) REFERENCES orders(order_id));"""))
    
  
    conn.execute(text("""
        CREATE TABLE order_payments (
        order_id VARCHAR(50),
        payment_sequential INT,
        payment_type VARCHAR(25),
        payment_installments INT,
        payment_value DECIMAL(10,2),
        FOREIGN KEY (order_id) REFERENCES orders(order_id));"""))



    customer_df.to_sql('customers', engine, if_exists='append', index=False)
    orders_df.to_sql('orders', engine, if_exists='append', index=False)
    products_df.to_sql('products', engine, if_exists='append', index=False)
    sellers_df.to_sql('sellers',engine, if_exists='append',index=False)
    order_items_df.to_sql('order_items', engine, if_exists='append', index=False)
    reviews_df.to_sql('reviews',engine, if_exists='append',index=False)
    order_payments_df.to_sql('order_payments',engine, if_exists='append',index=False)

    engine.dispose()
    print("All data loaded successfully!")
# with engine.connect() as conn:
#     customer_types = {
#         'customer_id': VARCHAR(50),
#         'customer_unique_id': VARCHAR(50),
#         'customer_zip_code_prefix': VARCHAR(5),
#         'customer_city': VARCHAR(50),
#         'customer_state': VARCHAR(2),
       
#     }
#     orders_types = {
#         'order_id': VARCHAR(50),
#         'customer_id': VARCHAR(50),
#         'order_status': VARCHAR(20),
#         'order_purchase_timestamp': DateTime(),
#         'order_approved_at': DateTime(),
#         'order_delivered_carrier_date': DateTime(),
#         'order_delivered_customer_date': DateTime(),
#         'order_estimated_delivery_date': DateTime()
#     }

#     order_items_types = {
#         'order_id': VARCHAR(50),
#         'order_item_id':Integer(),
#         'product_id': VARCHAR(50),    
#         'seller_id': VARCHAR(50),
#         'shipping_limit_date': DateTime(),  
#         'price': DECIMAL(10,2),
#         'freight_value': DECIMAL(10,2)   
#     }

#     products_types = {
#         'product_id': VARCHAR(50),    
#         'product_category_name': VARCHAR(255),
#         'product_name_length': Integer(),
#         'product_description_length': Integer(),
#         'product_photos_qty': Integer(),
#         'product_weight_g': Integer(),
#         'product_length_cm': Integer(),
#         'product_height_cm': Integer(),
#         'product_width_cm': Integer()
#     }
#     reviews_types = {
#         'review_id': VARCHAR(50),
#         'order_id': VARCHAR(50),
#         'review_score': Integer(),
#         'review_comment_title': VARCHAR(255),
#         'review_comment_message': VARCHAR(500),
#         'review_creation_date': DateTime(),
#         'review_answer_timestamp': DateTime()
#      }
    
#     customer_df.to_sql('customers', conn, if_exists='replace', dtype=customer_types, index=False)
#     # orders_df.to_sql('orders', conn, if_exists='replace', dtype=orders_types, index=False)  
#     # order_items_df.to_sql('order_items', conn, if_exists='replace', dtype=order_items_types, index=False)
#     # products_df.to_sql('products', conn, if_exists='replace', dtype=products_types, index=False)  
#     # reviews_df.to_sql('reviews', conn, if_exists='replace', dtype=reviews_types, index=False)
#     # print("Data has been successfully pushed to the MySQL database.")

    

# # with engine.connect() as conn:
# #     conn.execute(text("""ALTER table customers ADD PRIMARY KEY(customer_id)"""))
# #     conn.execute(text("""ALTER table orders ADD PRIMARY KEY(order_id)"""))
# #     conn.execute(text("""ALTER table products ADD PRIMARY KEY(product_id)"""))
# #     # conn.execute(text("""ALTER table reviews ADD PRIMARY KEY(review_id)"""))
# #     conn.execute(text("""ALTER table order_items ADD PRIMARY KEY(order_id,order_item_id)"""))
# #     conn.execute(text("""ALTER TABLE orders ADD CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id)REFERENCES customers(customer_id) ON DELETE CASCADE ON UPDATE CASCADE"""))
# #     conn.execute(text("""ALTER TABLE order_items ADD CONSTRAINT fk_items_order FOREIGN KEY (order_id)REFERENCES orders(order_id) ON DELETE CASCADE ON UPDATE CASCADE"""))
# #     conn.execute(text("""ALTER TABLE order_items ADD CONSTRAINT fk_items_product FOREIGN KEY (product_id)REFERENCES products(product_id) ON DELETE CASCADE ON UPDATE CASCADE"""))
# #     conn.execute(text("""ALTER TABLE reviews ADD CONSTRAINT fk_reviews_order FOREIGN KEY (order_id)REFERENCES orders(order_id)) ON DELETE CASCADE ON UPDATE CASCADE """))
# #     print("Relationships created successfully")
    


#     # customer_df.to_sql('customers', conn, if_exists='append', dtype=customer_types, index=False)
#     # orders_df.to_sql('orders', conn, if_exists='append', dtype=orders_types, index=False)  
#     # order_items_df.to_sql('order_items', conn, if_exists='append', dtype=order_items_types, index=False)
#     # products_df.to_sql('products', conn, if_exists='append', dtype=products_types, index=False)  
#     # reviews_df.to_sql('reviews', conn, if_exists='append', dtype=reviews_types, index=False)
#     # print("Data has been updated  to the MySQL database.")

# with engine.connect() as conn:
#     result = conn.execute(text("SELECT count(distinct customer_id) FROM customers"))
#     customer_count = result.scalar()
#     print(f"Number of records in customers table: {customer_count}")    



