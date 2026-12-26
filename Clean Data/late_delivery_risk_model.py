"""
Late Delivery Risk Prediction Model
------------------------------------
Business goal: Flag orders at high risk of late delivery AT ORDER TIME
(before shipment), so planners can intervene (expedite, re-route, or
proactively notify the customer).

IMPORTANT: only pre-shipment-known features are used. 'days_for_shipping_real'
and 'delivery_status' are outcomes known only AFTER shipping, so they are
excluded to avoid data leakage.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix
import joblib

df = pd.read_csv('C:/Users/DELL/OneDrive/Desktop/Supply chain project/Clean Data/supply_chain_clean.csv')

# Pre-shipment-known features only
FEATURES = [
    'shipping_mode', 'order_region', 'market', 'customer_segment',
    'category_name', 'department_name', 'order_item_quantity',
    'days_for_shipment_scheduled', 'order_item_discount_rate',
    'order_month', 'order_weekday', 'order_item_product_price'
]
TARGET = 'late_delivery_risk'

data = df[FEATURES + [TARGET]].dropna()
X = data[FEATURES]
y = data[TARGET]

cat_cols = ['shipping_mode', 'order_region', 'market', 'customer_segment',
            'category_name', 'department_name', 'order_weekday']
num_cols = [c for c in FEATURES if c not in cat_cols]

preprocessor = ColumnTransformer([
    ('cat', OneHotEncoder(handle_unknown='ignore'), cat_cols)
], remainder='passthrough')

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model = Pipeline([
    ('prep', preprocessor),
    ('clf', RandomForestClassifier(n_estimators=200, max_depth=12, random_state=42, n_jobs=-1))
])

model.fit(X_train, y_train)
preds = model.predict(X_test)
proba = model.predict_proba(X_test)[:, 1]

print("=== Model Performance: Late Delivery Risk Prediction ===\n")
print(classification_report(y_test, preds, target_names=['On-time', 'Late']))
print("ROC-AUC:", round(roc_auc_score(y_test, proba), 4))
print("\nConfusion Matrix:\n", confusion_matrix(y_test, preds))

# Feature importance (top drivers of late delivery — the real business insight)
ohe_cols = model.named_steps['prep'].named_transformers_['cat'].get_feature_names_out(cat_cols)
all_cols = list(ohe_cols) + num_cols
importances = model.named_steps['clf'].feature_importances_
imp_df = pd.DataFrame({'feature': all_cols, 'importance': importances}) \
    .sort_values('importance', ascending=False).head(15)
print("\n=== Top 15 Drivers of Late Delivery ===")
print(imp_df.to_string(index=False))

joblib.dump(model, 'C:/Users/DELL/OneDrive/Desktop/Supply chain project/Clean Data/late_delivery_model.pkl')
print("\nModel saved to late_delivery_model.pkl")