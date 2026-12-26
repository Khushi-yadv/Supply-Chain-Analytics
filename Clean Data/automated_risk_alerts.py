"""
Automated Late-Delivery Risk Alert Generator
----------------------------------------------
Simulates a daily automation job: scores each new order with the trained
model, flags high-risk orders (probability > threshold), and writes an
alert file that planners/ops teams would act on (expedite shipment,
proactively notify customer, or re-route).

In production this would run as a scheduled job (Airflow/cron) reading
from the order-management system and writing to a shared dashboard /
sending Slack-Teams alerts. Here it's simulated end-to-end on a holdout
batch of orders so the full pipeline is demonstrable.
"""

import pandas as pd
import joblib
from datetime import datetime

RISK_THRESHOLD = 0.65  # flag orders where predicted late-probability > 65%

FEATURES = [
    'shipping_mode', 'order_region', 'market', 'customer_segment',
    'category_name', 'department_name', 'order_item_quantity',
    'days_for_shipment_scheduled', 'order_item_discount_rate',
    'order_month', 'order_weekday', 'order_item_product_price'
]

def run_daily_risk_scan(input_path, model_path, output_path, sample_size=500):
    model = joblib.load(model_path)
    df = pd.read_csv(input_path)

    # simulate "today's incoming orders" as a random daily batch
    batch = df.sample(n=sample_size, random_state=None).copy()
    X = batch[FEATURES].dropna()
    batch = batch.loc[X.index]

    batch['predicted_late_probability'] = model.predict_proba(X)[:, 1]
    batch['risk_flag'] = batch['predicted_late_probability'].apply(
        lambda p: 'HIGH RISK' if p > RISK_THRESHOLD else 'OK'
    )

    alerts = batch[batch['risk_flag'] == 'HIGH RISK'][
        ['order_id', 'order_region', 'shipping_mode', 'category_name',
         'customer_segment', 'predicted_late_probability']
    ].sort_values('predicted_late_probability', ascending=False)

    alerts.to_csv(output_path, index=False)

    print(f"[{datetime.now():%Y-%m-%d %H:%M}] Scanned {len(batch)} orders")
    print(f"Flagged {len(alerts)} HIGH RISK orders ({100*len(alerts)/len(batch):.1f}%)")
    print(f"Alert file written to: {output_path}")
    return alerts

if __name__ == "__main__":
    run_daily_risk_scan(
        input_path='C:/Users/DELL/OneDrive/Desktop/Supply chain project/Clean Data/supply_chain_clean.csv',
        model_path='C:/Users/DELL/OneDrive/Desktop/Supply chain project/Clean Data/late_delivery_model.pkl',
        output_path='C:/Users/DELL/OneDrive/Desktop/Supply chain project/Clean Data/daily_risk_alerts.csv'
    )