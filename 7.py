import pandas as pd

#7
print("\n7\n")

arr = pd.read_csv('orders.csv')

df1 = arr.copy()

df1['client_clean'] = df1['client'].str.strip().str.title()
df1['city_clean'] = df1['city'].str.strip().str.title()
df1['category_clean'] = df1['category'].str.strip().str.lower()
df1['product_clean'] = df1['product'].str.strip().str.upper()
df1['revenue'] = (df1['qty'] * df1['price'] * (1 - df1['discount'])).round(2)

print(df1.to_string())


#8
print("\n8\n")

df2 = df1.copy()

df2['revenue_rank'] = df2['revenue'].rank(method='dense', ascending=False)

df2 = df2.sort_values(['revenue', 'order_date'], ascending=[False, True])

print(df2.to_string())


#9
print("\n9\n")

df3 = df2.copy()

df3['order_date'] = pd.to_datetime(df3['order_date'])

df3['order_year'] = df3['order_date'].dt.year
df3['order_month'] = df3['order_date'].dt.month
df3['order_quarter'] = df3['order_date'].dt.quarter

df3['order_weekday'] = df3['order_date'].dt.day_name()
df3['is_weekend'] = df3['order_date'].dt.day_of_week >= 5

df3['delivery_date'] = df3['order_date'] + pd.to_timedelta(df3['delivery_days'], unit='D')

df3['days_to_month_end'] = (df3['order_date'] + pd.offsets.MonthEnd(0) - df3['order_date']).dt.days

print(df3.to_string())


#10
print("\n10\n")

df4 = df3.copy()

df4['duplicate_group_flag'] = df4.duplicated(
    subset=['client_clean', 'order_date', 'product_clean'],
    keep=False
)

df4 = df4.sort_values('revenue', ascending=False)

df4 = df4.drop_duplicates(
    subset=['client_clean', 'order_date', 'product_clean']
)

df4 = df4.sort_values('order_id')

print(df4.to_string())


#11
print("\n11\n")

df5 = df4.copy()

df5['revenue_segment'] = pd.cut(
    df5['revenue'],
    bins=[0, 1000, 5000, 20000, float('inf')],
    labels=['low', 'medium', 'high', 'vip'],
    right=False
)

df5['status_ru'] = df5['status'].map({
    'new': 'новый',
    'paid': 'оплачен',
    'shipped': 'отправлен',
    'cancelled': 'отменён',
    'returned': 'возврат'
})

df5['promo_used'] = df5['promo_code'] != 'NO_PROMO'

print(df5.to_string())


#12
print("\n12\n")

df6 = df5.copy()

def priority(row):
    if row['status'] == 'cancelled' or row['status'] == 'returned':
        return 'archive'
    elif row['revenue'] >= 20000 and row['delivery_days'] <= 3:
        return 'A'
    elif row['revenue'] >= 5000:
        return 'B'
    else:
        return 'C'

df6['priority'] = df6.apply(priority, axis=1)

df6['manager_email'] = df6['manager'].str.lower().str.replace(' ', '.', regex=False) + '@shop.ru'

df6['final_comment'] = df6['client_clean'] + ': ' + df6['priority'] + ', ' + df6['revenue_segment'].astype(str)

print(df6.to_string())

df6.to_csv('orders_final.csv', index=False)