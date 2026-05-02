import os
import matplotlib
matplotlib.use('Agg')  
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
from sqlalchemy import create_engine

engine = create_engine("mysql+mysqlconnector://root:password@localhost/ease_exam")

base_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(base_dir, "pathao_analysis")
os.makedirs(output_dir, exist_ok=True)

df = pd.read_sql("SELECT * FROM pathao_food_orders", con=engine)
df['order_date'] = pd.to_datetime(df['order_date'])

print("order_time dtype:", df['order_time'].dtype)
print(df['order_time'].head())

daily_revenue = df.groupby('order_date')['total_amount'].sum().reset_index()

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(daily_revenue['order_date'], daily_revenue['total_amount'],
        marker='o', color='steelblue', linewidth=2)
ax.fill_between(daily_revenue['order_date'], daily_revenue['total_amount'],
                alpha=0.15, color='steelblue')
ax.set_title('Daily Revenue Trend', fontsize=15, fontweight='bold')
ax.set_xlabel('Date')
ax.set_ylabel('Total Revenue')
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))
plt.xticks(rotation=45)
ax.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, '1_daily_revenue.png'), dpi=150)
plt.close()

# ─── 2. Top 10 Restaurants by Revenue ────────────────────────
top_restaurants = (df.groupby('restaurant_name')['total_amount']
                   .sum()
                   .sort_values(ascending=False)
                   .head(10))

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.barh(top_restaurants.index, top_restaurants.values, color='tomato')
ax.bar_label(bars, fmt='%.0f', padding=5)
ax.set_title('Top 10 Restaurants by Revenue', fontsize=15, fontweight='bold')
ax.set_xlabel('Total Revenue')
ax.invert_yaxis()
ax.grid(True, axis='x', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, '2_top_restaurants.png'), dpi=150)
plt.close()

# ─── 3. Most Ordered Items ────────────────────────────────────
top_items = (df.groupby('item_ordered')['quantity']
             .sum()
             .sort_values(ascending=False)
             .head(10))

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.bar(top_items.index, top_items.values, color='mediumseagreen')
ax.bar_label(bars, padding=3)
ax.set_title('Top 10 Most Ordered Items', fontsize=15, fontweight='bold')
ax.set_xlabel('Item')
ax.set_ylabel('Total Quantity Ordered')
plt.xticks(rotation=30, ha='right')
ax.grid(True, axis='y', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, '3_top_items.png'), dpi=150)
plt.close()

# ─── 4. Order Status Breakdown ───────────────────────────────
status_counts = df['order_status'].value_counts()

fig, ax = plt.subplots(figsize=(7, 7))
ax.pie(status_counts.values,
       labels=status_counts.index,
       autopct='%1.1f%%',
       startangle=140,
       colors=['mediumseagreen', 'tomato', 'steelblue', 'orange', 'violet'])
ax.set_title('Order Status Breakdown', fontsize=15, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(output_dir, '4_order_status.png'), dpi=150)
plt.close()

payment_rev = df.groupby('payment_method')['total_amount'].sum()

fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(payment_rev.index, payment_rev.values, color='slateblue')
ax.bar_label(bars, fmt='%.0f', padding=3)
ax.set_title('Revenue by Payment Method', fontsize=15, fontweight='bold')
ax.set_xlabel('Payment Method')
ax.set_ylabel('Total Revenue')
ax.grid(True, axis='y', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, '5_payment_method.png'), dpi=150)
plt.close()

# Handle timedelta (MySQL returns time as timedelta)
if pd.api.types.is_timedelta64_dtype(df['order_time']):
    df['hour'] = df['order_time'].dt.components['hours']
else:
    df['hour'] = df['order_time'].astype(str).str.split(':').str[0].astype(int)

hourly_orders = df.groupby('hour').size()

fig, ax = plt.subplots(figsize=(12, 5))
ax.bar(hourly_orders.index, hourly_orders.values, color='darkorange')
ax.set_title('Orders by Hour of Day', fontsize=15, fontweight='bold')
ax.set_xlabel('Hour (24h)')
ax.set_ylabel('Number of Orders')
ax.set_xticks(range(0, 24))
ax.grid(True, axis='y', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, '6_orders_by_hour.png'), dpi=150)
plt.close()

avg_stars = (df.groupby('restaurant_name')['review_stars']
             .mean()
             .sort_values(ascending=False)
             .head(10))

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.barh(avg_stars.index, avg_stars.values, color='gold')
ax.bar_label(bars, fmt='%.2f', padding=5)
ax.set_title('Top 10 Restaurants by Avg Review Stars', fontsize=15, fontweight='bold')
ax.set_xlabel('Average Stars')
ax.set_xlim(0, 5)
ax.invert_yaxis()
ax.grid(True, axis='x', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, '7_top_rated_restaurants.png'), dpi=150)
plt.close()

area_revenue = (df.groupby('delivery_area')['total_amount']
                .sum()
                .sort_values(ascending=False)
                .head(10))

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.bar(area_revenue.index, area_revenue.values, color='cornflowerblue')
ax.bar_label(bars, fmt='%.0f', padding=3)
ax.set_title('Revenue by Delivery Area (Top 10)', fontsize=15, fontweight='bold')
ax.set_xlabel('Delivery Area')
ax.set_ylabel('Total Revenue')
plt.xticks(rotation=30, ha='right')
ax.grid(True, axis='y', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, '8_revenue_by_area.png'), dpi=150)
plt.close()

avg_delivery = (df.groupby('restaurant_area')['delivery_time_min']
                .mean()
                .sort_values()
                .head(10))

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.barh(avg_delivery.index, avg_delivery.values, color='mediumpurple')
ax.bar_label(bars, fmt='%.1f min', padding=5)
ax.set_title('Fastest Delivery Areas (Avg Delivery Time)', fontsize=15, fontweight='bold')
ax.set_xlabel('Avg Delivery Time (minutes)')
ax.invert_yaxis()
ax.grid(True, axis='x', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, '9_delivery_time_by_area.png'), dpi=150)
plt.close()

fig, ax = plt.subplots(figsize=(9, 6))
ax.scatter(df['discount'], df['total_amount'],
           alpha=0.4, color='tomato', edgecolors='white', linewidths=0.5)
ax.set_title('Discount vs Total Amount', fontsize=15, fontweight='bold')
ax.set_xlabel('Discount Given')
ax.set_ylabel('Total Amount Paid')
ax.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, '10_discount_vs_total.png'), dpi=150)
plt.close()

print(f"\n✅ All 10 charts saved to {output_dir}")