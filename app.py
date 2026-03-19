import streamlit as st
import requests
from PIL import Image

# API_URL = "http://127.0.0.1:8000/predict"

API_URL = "http://localhost:8000/predict"

st.markdown("<h1 style='text-align: center;'>Customer Churn Prediction</h1>", unsafe_allow_html=True)

image = Image.open('image.png')
image2 = Image.open('image.png')
st.image(image)
st.title("Predicting Customer Churn")
if 1 == 1:
    col1, col2 = st.columns(2)
    with col1:
        gender = st.selectbox('Gender:', ['female', 'male'])
        seniorcitizen = st.selectbox('Customer is a senior citizen:', ['no', 'yes'])
        partner = st.selectbox('Customer has a partner:', ['yes', 'no'])
        dependents = st.selectbox('Customer has dependents:', ['yes', 'no'])
        phoneservice = st.selectbox('Customer has phone service:', ['yes', 'no'])
        multiplelines = st.selectbox('Multiple lines:', ['no', 'yes', 'no phone service'])
        internetservice = st.selectbox('Internet service:', ['fiber optic', 'dsl', 'no'])
        onlinesecurity = st.selectbox('Online security:', ['no', 'yes', 'no internet service'])

    with col2:
        onlinebackup = st.selectbox('Online backup:', ['no', 'yes', 'no internet service'])
        deviceprotection = st.selectbox('Device protection:', ['no', 'yes', 'no internet service'])
        techsupport = st.selectbox('Tech support:', ['no', 'yes', 'no internet service'])
        streamingtv = st.selectbox('Streaming TV:', ['no', 'yes', 'no internet service'])
        streamingmovies = st.selectbox('Streaming movies:', ['no', 'yes', 'no internet service'])
        contract = st.selectbox('Contract type:', ['month-to-month', 'one year', 'two year'])
        paperlessbilling = st.selectbox('Paperless billing:', ['yes', 'no'])
        paymentmethod = st.selectbox('Payment method:', [
            'electronic check', 'mailed check', 'bank transfer (automatic)', 'credit card (automatic)'
        ])

    # Numerical inputs
    st.divider()
    tenure = st.slider('Tenure (Months):', min_value=0, max_value=72, value=12)
    monthlycharges = st.number_input('Monthly Charges:', min_value=18.0, max_value=120.0, value=65.0)

    if st.button("Predict Churn"):
        payload = {
            "gender": 1 if gender == 'male' else 0,
            "SeniorCitizen": 1 if seniorcitizen == 'yes' else 0,
            "Partner": 1 if partner == 'yes' else 0,
            "Dependents": 1 if dependents == 'yes' else 0,
            "tenure": tenure,
            "PhoneService": 1 if phoneservice == 'yes' else 0,
            "OnlineSecurity": 1 if onlinesecurity == 'yes' else 0,
            "OnlineBackup": 1 if onlinebackup == 'yes' else 0,
            "DeviceProtection": 1 if deviceprotection == 'yes' else 0,
            "TechSupport": 1 if techsupport == 'yes' else 0,
            "StreamingTV": 1 if streamingtv == 'yes' else 0,
            "StreamingMovies": 1 if streamingmovies == 'yes' else 0,
            "PaperlessBilling": 1 if paperlessbilling == 'yes' else 0,
            "PaymentMethod": ['electronic check', 'mailed check', 'bank transfer (automatic)', 'credit card (automatic)'].index(paymentmethod),
            "MonthlyCharges": monthlycharges,

            # Contract
            "Contract_Month_to_month": contract == 'month-to-month',
            "Contract_One_year": contract == 'one year',
            "Contract_Two_year": contract == 'two year',

            # Multiple Lines
            "MultipleLines_No": multiplelines == 'no',
            "MultipleLines_No_phone_service": multiplelines == 'no phone service',
            "MultipleLines_Yes": multiplelines == 'yes',

            # Internet Service
            "InternetService_DSL": internetservice == 'dsl',
            "InternetService_Fiber_optic": internetservice == 'fiber optic',
            "InternetService_No": internetservice == 'no'
        }

        response = requests.post(API_URL, json=payload)

        if response.status_code == 200:
            result = response.json()
            # Change 'Churn_Prediction' to 'churn' to match your API response
            # if(result['Churn_Probability'] > 0.5):
            #     risk = "High Risk"
            #     color = "inverse"
            # else:
            #     risk = "Low Risk"
            #     color = "green"
            # st.metric(label="Churn Risk", value=f"{result['Churn_Probability']:.2f}", delta=risk, delta_color=color)
            # st.success(f"Churn Probability: {result['Churn_Probability']:.2f}. Churn Prediction: {'Yes' if result['Churn_Prediction'] else 'No'}")
            # st.info(f"Explanation: {result['explanation']}")
            prob = result['Churn_Probability']

            # Define thresholds and visual cues
            if prob >= 0.7:
                risk_level = "CRITICAL RISK"
                risk_desc = "Immediate retention action required."
                color = "inverse" # Red
                status_type = "error"
            elif 0.4 <= prob < 0.7:
                risk_level = "MODERATE RISK"
                risk_desc = "Customer showing signs of dissatisfaction."
                color = "off" # Gray/Neutral
                status_type = "warning"
            else:
                risk_level = "LOW RISK"
                risk_desc = "Customer is currently stable."
                color = "normal" # Green
                status_type = "success"

            # --- UI Layout ---
            col_metric, col_status = st.columns([1, 2])

            with col_metric:
                st.metric(
                    label="Churn Probability", 
                    value=f"{prob:.1%}", 
                    delta=risk_level, 
                    delta_color=color
                )

            with col_status:
                # Use the appropriate callout box based on risk
                status_func = getattr(st, status_type) 
                status_func(f"**{risk_level}:** {risk_desc}")
                # Optional: Add a visual progress bar to show how close they are to churning
                # st.progress(prob)
            st.divider()
            st.subheader("🎯 Key Risk Factors")

            # Using a container to group the reasons visually
            with st.container():
                st.markdown(f"💡 **Reasons that lead to Churn:** {result['explanation1']}")
                st.markdown(f"🔍 **Reasons that reduce churn risk:** {result['explanation2']}")
        else:
            st.error("API call failed")

else:
    st.info("We live in a Twilight World")