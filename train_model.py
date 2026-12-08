import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

# veriyi yukle
df = pd.read_csv("data/loan_data.csv")

# aykiri yas degerlerini temizle (ornegin 100 ustu hatali kayitlar)
df = df[df["person_age"] <= 100].copy()

X = df.drop(columns=["loan_status"])
y = df["loan_status"]

num_cols = [
    "person_age",
    "person_income",
    "person_emp_exp",
    "loan_amnt",
    "loan_int_rate",
    "loan_percent_income",
    "cb_person_cred_hist_length",
    "credit_score",
]

cat_cols = [
    "person_gender",
    "person_education",
    "person_home_ownership",
    "loan_intent",
    "previous_loan_defaults_on_file",
]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

preprocessor = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), num_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
    ]
)

models = {
    "logistic_regression": LogisticRegression(max_iter=1000, random_state=42),
    "random_forest": RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
    "xgboost": XGBClassifier(
        n_estimators=200,
        learning_rate=0.05,
        max_depth=5,
        random_state=42,
        eval_metric="logloss",
    ),
}

best_model_name = None
best_pipeline = None
best_f1 = 0.0

print("model kiyaslama sonuclari:")
print("-" * 55)

for name, model in models.items():
    pipe = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("classifier", model),
    ])

    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)
    y_prob = pipe.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    auc = roc_auc_score(y_test, y_prob)

    print(f"{name:<20} | acc: {acc:.4f} | f1: {f1:.4f} | roc_auc: {auc:.4f}")

    if f1 > best_f1:
        best_f1 = f1
        best_model_name = name
        best_pipeline = pipe

print("-" * 55)
print(f"secilen en iyi model: {best_model_name} (f1: {best_f1:.4f})")

joblib.dump(best_pipeline, "model_pipeline.pkl")
print("model_pipeline.pkl basariyla kaydedildi.")