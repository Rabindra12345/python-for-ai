import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import create_engine
from prophet import Prophet
from datetime import datetime

engine = create_engine("mysql+mysqlconnector://root:password@localhost/ease_exam")

base_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(base_dir, "pathao_predictions")
os.makedirs(output_dir, exist_ok=True)

# ─── Load & Prepare Data ─────────────────────────────────────
df = pd.read_sql("SELECT order_date, total_amount FROM pathao_food_orders", con=engine)
df['order_date'] = pd.to_datetime(df['order_date'])

# Prophet requires columns named 'ds' and 'y'
daily_revenue = (df.groupby('order_date')['total_amount']
                 .sum()
                 .reset_index()
                 .rename(columns={'order_date': 'ds', 'total_amount': 'y'}))

print(f"Training data: {daily_revenue['ds'].min().date()} → {daily_revenue['ds'].max().date()}")
print(f"Total days: {len(daily_revenue)}")

# ─── Train Prophet Model ─────────────────────────────────────
model = Prophet(
    yearly_seasonality=True,
    weekly_seasonality=True,
    daily_seasonality=False,
    changepoint_prior_scale=0.05,  # controls trend flexibility
    seasonality_prior_scale=10,
)
model.fit(daily_revenue)

# ─── 1. This Month Prediction (May 2026) ─────────────────────
today = datetime.today()
month_end = pd.Timestamp(year=today.year, month=today.month,
                         day=pd.Timestamp(year=today.year, month=today.month, day=1).days_in_month)
days_remaining = (month_end - pd.Timestamp(today.date())).days + 1

future_month = model.make_future_dataframe(periods=days_remaining, freq='D')
forecast_month = model.predict(future_month)

# Filter to current month only
current_month_forecast = forecast_month[
    forecast_month['ds'].dt.month == today.month
]
current_month_actual = daily_revenue[
    daily_revenue['ds'].dt.month == today.month
]

fig, ax = plt.subplots(figsize=(14, 6))
# Actual so far
ax.plot(current_month_actual['ds'], current_month_actual['y'],
        color='steelblue', marker='o', linewidth=2, label='Actual Revenue')
# Predicted
ax.plot(current_month_forecast['ds'], current_month_forecast['yhat'],
        color='tomato', linewidth=2, linestyle='--', label='Predicted Revenue')
# Confidence interval
ax.fill_between(current_month_forecast['ds'],
                current_month_forecast['yhat_lower'],
                current_month_forecast['yhat_upper'],
                alpha=0.2, color='tomato', label='Confidence Range')
# Monthly total prediction annotation
predicted_total = current_month_forecast['yhat'].sum()
ax.annotate(f"Predicted Month Total: {predicted_total:,.0f}",
            xy=(0.98, 0.95), xycoords='axes fraction',
            ha='right', fontsize=11, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.4', facecolor='lightyellow', edgecolor='gray'))
ax.set_title(f"Revenue Prediction — {today.strftime('%B %Y')}",
             fontsize=15, fontweight='bold')
ax.set_xlabel('Date')
ax.set_ylabel('Revenue')
ax.legend()
ax.grid(True, linestyle='--', alpha=0.5)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, '1_this_month_prediction.png'), dpi=150)
plt.close()
print("✅ Chart 1 saved: This Month Prediction")

# ─── 2. Full Year 2026 Prediction ────────────────────────────
year_end = pd.Timestamp('2026-12-31')
days_to_year_end = (year_end - daily_revenue['ds'].max()).days

future_year = model.make_future_dataframe(periods=max(days_to_year_end, 1), freq='D')
forecast_year = model.predict(future_year)

forecast_2026 = forecast_year[forecast_year['ds'].dt.year == 2026]
actual_2026 = daily_revenue[daily_revenue['ds'].dt.year == 2026]

fig, ax = plt.subplots(figsize=(16, 6))
ax.plot(actual_2026['ds'], actual_2026['y'],
        color='steelblue', linewidth=2, label='Actual Revenue')
ax.plot(forecast_2026['ds'], forecast_2026['yhat'],
        color='tomato', linewidth=2, linestyle='--', label='Predicted Revenue')
ax.fill_between(forecast_2026['ds'],
                forecast_2026['yhat_lower'],
                forecast_2026['yhat_upper'],
                alpha=0.2, color='tomato', label='Confidence Range')
# Yearly total
predicted_year_total = forecast_2026['yhat'].sum()
actual_year_total = actual_2026['y'].sum()
ax.annotate(f"Actual so far: {actual_year_total:,.0f}\nPredicted full year: {predicted_year_total:,.0f}",
            xy=(0.02, 0.95), xycoords='axes fraction',
            ha='left', fontsize=11, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.4', facecolor='lightyellow', edgecolor='gray'))
ax.set_title('Revenue Prediction — Full Year 2026', fontsize=15, fontweight='bold')
ax.set_xlabel('Date')
ax.set_ylabel('Revenue')
ax.legend()
ax.grid(True, linestyle='--', alpha=0.5)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, '2_full_year_2026_prediction.png'), dpi=150)
plt.close()
print("✅ Chart 2 saved: Full Year 2026 Prediction")

# ─── 3. Next Quarter Q3 (Jul–Sep 2026) Prediction ────────────
q3_start = pd.Timestamp('2026-07-01')
q3_end = pd.Timestamp('2026-09-30')
days_to_q3_end = (q3_end - daily_revenue['ds'].max()).days

future_q3 = model.make_future_dataframe(periods=max(days_to_q3_end, 1), freq='D')
forecast_q3 = model.predict(future_q3)

forecast_q3_only = forecast_q3[
    (forecast_q3['ds'] >= q3_start) & (forecast_q3['ds'] <= q3_end)
]

# Monthly breakdown within Q3
forecast_q3_only = forecast_q3_only.copy()
forecast_q3_only['month'] = forecast_q3_only['ds'].dt.strftime('%B')
monthly_q3 = forecast_q3_only.groupby('month')['yhat'].sum()
# Preserve calendar order
month_order = ['July', 'August', 'September']
monthly_q3 = monthly_q3.reindex(month_order)

fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Left: Daily Q3 forecast line
axes[0].plot(forecast_q3_only['ds'], forecast_q3_only['yhat'],
             color='mediumseagreen', linewidth=2, label='Predicted Revenue')
axes[0].fill_between(forecast_q3_only['ds'],
                     forecast_q3_only['yhat_lower'],
                     forecast_q3_only['yhat_upper'],
                     alpha=0.2, color='mediumseagreen', label='Confidence Range')
q3_total = forecast_q3_only['yhat'].sum()
axes[0].annotate(f"Q3 Total Predicted: {q3_total:,.0f}",
                 xy=(0.98, 0.95), xycoords='axes fraction',
                 ha='right', fontsize=11, fontweight='bold',
                 bbox=dict(boxstyle='round,pad=0.4', facecolor='lightyellow', edgecolor='gray'))
axes[0].set_title('Q3 2026 Daily Revenue Forecast', fontsize=13, fontweight='bold')
axes[0].set_xlabel('Date')
axes[0].set_ylabel('Revenue')
axes[0].legend()
axes[0].grid(True, linestyle='--', alpha=0.5)
plt.setp(axes[0].xaxis.get_majorticklabels(), rotation=45)

# Right: Monthly bar breakdown
bars = axes[1].bar(monthly_q3.index, monthly_q3.values,
                   color=['steelblue', 'tomato', 'mediumseagreen'])
axes[1].bar_label(bars, fmt='%.0f', padding=5, fontweight='bold')
axes[1].set_title('Q3 2026 Monthly Revenue Breakdown', fontsize=13, fontweight='bold')
axes[1].set_xlabel('Month')
axes[1].set_ylabel('Predicted Revenue')
axes[1].grid(True, axis='y', linestyle='--', alpha=0.5)

plt.suptitle('Next Quarter Prediction — Q3 2026 (Jul–Sep)',
             fontsize=15, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, '3_q3_quarter_prediction.png'),
            dpi=150, bbox_inches='tight')
plt.close()
print("✅ Chart 3 saved: Q3 Quarter Prediction")

# ─── 4. Bonus — Prophet Components (Trend + Seasonality) ─────
fig = model.plot_components(forecast_year)
plt.suptitle('Revenue Trend & Seasonality Breakdown',
             fontsize=13, fontweight='bold', y=1.01)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, '4_trend_seasonality_components.png'),
            dpi=150, bbox_inches='tight')
plt.close()
print("✅ Chart 4 saved: Trend & Seasonality Components")

# ─── Summary Print ────────────────────────────────────────────
print("\n" + "="*50)
print("📊 REVENUE PREDICTION SUMMARY")
print("="*50)
print(f"This Month ({today.strftime('%B %Y')}) Predicted Total : {predicted_total:,.0f}")
print(f"Full Year 2026 Predicted Total                  : {predicted_year_total:,.0f}")
print(f"Q3 2026 (Jul–Sep) Predicted Total               : {q3_total:,.0f}")
for month, val in zip(month_order, monthly_q3.values):
    print(f"  → {month}: {val:,.0f}")
print("="*50)
print(f"\n✅ All charts saved to: {output_dir}")