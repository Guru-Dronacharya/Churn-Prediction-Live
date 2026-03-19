import pickle
import pandas as pd
from fastapi import FastAPI
import uvicorn
from typing import Dict, Any
from pydantic import BaseModel, Field
from explain import generate_explanation

#request

class CustomerRequest(BaseModel):
    gender: int = Field(..., ge=0, le=1, description="0 or 1")
    SeniorCitizen: int = Field(..., ge=0, le=1)
    Partner: int = Field(..., ge=0, le=1)
    Dependents: int = Field(..., ge=0, le=1)

    tenure: int = Field(..., ge=0, le=72)

    PhoneService: int = Field(..., ge=0, le=1)
    OnlineSecurity: int = Field(..., ge=0, le=1)
    OnlineBackup: int = Field(..., ge=0, le=1)
    DeviceProtection: int = Field(..., ge=0, le=1)
    TechSupport: int = Field(..., ge=0, le=1)
    StreamingTV: int = Field(..., ge=0, le=1)
    StreamingMovies: int = Field(..., ge=0, le=1)
    PaperlessBilling: int = Field(..., ge=0, le=1)

    PaymentMethod: int = Field(..., ge=0, le=3)

    MonthlyCharges: float = Field(..., gt=0)

    Contract_Month_to_month: bool
    Contract_One_year: bool
    Contract_Two_year: bool

    MultipleLines_No: bool
    MultipleLines_No_phone_service: bool
    MultipleLines_Yes: bool

    InternetService_DSL: bool
    InternetService_Fiber_optic: bool
    InternetService_No: bool

#response

class PredictResponse(BaseModel):
    Churn_Probability: float
    Churn_Prediction: int  # Changed from 'churn: bool'
    explanation1: str  # Add this field
    explanation2: str  # Add this field

app = FastAPI(title = "Churn-Prediction")

with open('model.pkl', 'rb') as file:
    pipeline = pickle.load(file)


def predict_single(customer):
    result = pipeline.predict_proba(customer)[0,1]
    return float(result)

@app.get("/")
def root():
    return {"message": "Churn Prediction API", "status": "running"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/predict")
def predict(customer: CustomerRequest) -> PredictResponse:
    churn = predict_single(customer.dict())
    explain, synopsis = generate_explanation(customer.dict())
    return PredictResponse(
        Churn_Probability=churn,
        Churn_Prediction=int(churn >= 0.5),
        explanation1=explain,
        explanation2=synopsis
    )


    
