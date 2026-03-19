import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import xgboost as xgb
from sklearn.feature_extraction import DictVectorizer
import pickle

def load_and_preprocess_data():
    df = pd.read_csv('Churn.csv')

    df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce')
    df['MonthlyCharges'] = pd.to_numeric(df['MonthlyCharges'], errors='coerce')
    df['tenure'] = pd.to_numeric(df['tenure'], errors='coerce')

    df_cleaned = df.dropna(subset=['TotalCharges'])

    df['TotalCharges'] = df['TotalCharges'].fillna(df['TotalCharges'].mean())

    binary_cols = [
        col for col in df.columns
        if set(df[col].dropna().unique()) == {"Yes", "No"}
    ]

    df[binary_cols] = df[binary_cols].replace({"Yes": 1, "No": 0})

    df['gender'] = df['gender'].replace({'Female': 1, 'Male': 0})

    columns_to_encode = ['Contract', 'MultipleLines', 'InternetService' ]
    CTE = ['OnlineSecurity', 'OnlineBackup',	'DeviceProtection',	'TechSupport', 'StreamingTV', 'StreamingMovies']
    df = pd.get_dummies(df, columns=columns_to_encode, drop_first=False)
    df[CTE] = df[CTE].replace({
        "Yes": 1,
        "No": 0,
        "No internet service": 0
    })

    df.drop('customerID', axis=1, inplace=True)

    le = LabelEncoder()
    df['PaymentMethod'] = le.fit_transform(df['PaymentMethod'])

    df.drop('TotalCharges', axis=1, inplace=True)
    return df

def train_model(df):
    X = df.drop(['Churn'],axis = 1)
    y = df['Churn']

    X_train, X_test, y_train, y_test = train_test_split(X,y,test_size = 0.2,random_state = 42)

    model = xgb.XGBClassifier(
        n_estimators=250,
        learning_rate=0.02,
        max_depth=None,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_lambda=1.0,
        eval_metric="logloss",
        random_state=42,
        n_jobs=-1,
        tree_method="hist"   # faster on CPUs
    )

    model.fit(
        X_train,
        y_train,
        eval_set=[(X_train, y_train), (X_test, y_test)],
        verbose=False
    )

    y_pred = model.predict(X_test)

    y_prob = model.predict_proba(X_test)[:, 1]

    pipeline = make_pipeline(
        DictVectorizer(),
        model
    )

    train_dict = X.to_dict(orient='records')

    pipeline.fit(train_dict, y)
    return pipeline

def save_model(filename, pipeline):
    with open(filename, 'wb') as file:
        pickle.dump(pipeline, file)
        print(f'Model saved to {filename}')

df = load_and_preprocess_data()
pipeline = train_model(df)
save_model('model.pkl', pipeline)

