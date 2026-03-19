import pandas as pd
import shap
import pickle
import numpy as np

class ChurnExplainer:
    def __init__(self, model_path='model.pkl'):
        with open(model_path, 'rb') as file:
            self.model = pickle.load(file)
        
        # Try to use TreeExplainer if the model is tree-based
        try:
            # Extract the actual model from the pipeline
            if hasattr(self.model, 'named_steps'):
                # It's a pipeline, get the last step (classifier)
                actual_model = self.model.steps[-1][1]
            else:
                actual_model = self.model
            
            # Use TreeExplainer for tree-based models (much faster)
            self.explainer = shap.TreeExplainer(actual_model)
        except Exception:
            # Fallback to a simpler approach with dummy background data
            # Create a dummy background dataset (you should ideally use real background data)
            n_features = 24  # Number of features in your model
            background = pd.DataFrame(np.zeros((1, n_features)))
            self.explainer = shap.KernelExplainer(self.model.predict, background)

    def generate_explanation(self, input_data: dict):
        """
        Returns a 1-2 line text summary of why the model made its decision.
        """
        X = pd.DataFrame([input_data])
        
        try:
            shap_values = self.explainer.shap_values(X)
            
            # Handle different SHAP value formats
            if isinstance(shap_values, list):
                # For binary classification, take the positive class
                values = shap_values[1][0] if len(shap_values) > 1 else shap_values[0][0]
            else:
                values = shap_values[0]
            
            # Create a series to easily sort features by their impact
            importance_df = pd.Series(values, index=X.columns)
            
            # Get top 2 features that increased churn risk (Positive SHAP)
            top_pushing = importance_df.sort_values(ascending=False).head(2)
            # Get top 1 feature that decreased churn risk (Negative SHAP)
            top_reducing = importance_df.sort_values(ascending=True).head(1)

            summary = f" {top_pushing.index[0]} and {top_pushing.index[1]}."
            synopsis = f"{top_reducing.index[0]}."
        
            
            return summary, synopsis
        except Exception as e:
            return f"Unable to generate explanation: {str(e)}"

# Create a global instance
_explainer = ChurnExplainer()

def generate_explanation(input_data: dict):
    """Standalone function that uses the global explainer instance"""
    return _explainer.generate_explanation(input_data)