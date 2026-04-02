from flask import Flask, request, jsonify, render_template
import joblib
import pandas as pd
import os

app = Flask(__name__)

# Load models and encoders on startup
MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')

# Features encoders
feature_encoders = joblib.load(os.path.join(MODEL_DIR, 'feature_encoders.pkl'))

# Target models
drug_model = joblib.load(os.path.join(MODEL_DIR, 'drug_name_xgb_model.pkl'))
risk_model = joblib.load(os.path.join(MODEL_DIR, 'risk_level_xgb_model.pkl'))
side_model = joblib.load(os.path.join(MODEL_DIR, 'side_effect_xgb_model.pkl'))

# Target encoders
drug_encoder = joblib.load(os.path.join(MODEL_DIR, 'drug_name_encoder.pkl'))
risk_encoder = joblib.load(os.path.join(MODEL_DIR, 'risk_level_encoder.pkl'))
side_encoder = joblib.load(os.path.join(MODEL_DIR, 'side_effect_encoder.pkl'))

# Precautions map
precautions_map = {
    "Paracetamol":"Avoid overdose; liver damage risk",
    "Ibuprofen":"Avoid on empty stomach; kidney risk",
    "Aspirin":"Avoid bleeding disorders",
    "Metformin":"Monitor kidney function",
    "Insulin":"Monitor blood sugar levels",
    "Amoxicillin":"Check penicillin allergy",
    "Ciprofloxacin":"Avoid in pregnancy",
    "Salbutamol":"Avoid overuse; heart rate risk",
    "Albuterol":"Avoid overuse; heart rate risk",
    "Lisinopril":"Monitor blood pressure",
    "Losartan":"Avoid in pregnancy",
    "Omeprazole":"Long-term use not recommended",
    "Pantoprazole":"Take before meals",
    "Sertraline":"Monitor mood changes",
    "Fluoxetine":"Avoid alcohol",
    "Alprazolam":"Risk of dependence",
    "Diazepam":"Avoid driving",
    "Vancomycin":"Monitor kidney function",
    "Meropenem":"Use under supervision",
    "Nitroglycerin":"Avoid sudden discontinuation; may cause chest pain rebound",
    "Fluticasone":"Rinse mouth after use; risk of oral thrush",
    "Amlodipine":"Do not stop abruptly; monitor for ankle swelling",
    "Naproxen":"Take with food; increases risk of stomach ulcers and cardiovascular events"
}

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        symptom = data['symptom']
        age = int(data['age'])
        weight = float(data['weight'])
        gender = data['gender']
        
        # Encode inputs
        symp_enc = feature_encoders['Symptom'].transform([symptom])[0]
        gen_enc = feature_encoders['Gender'].transform([gender])[0]
        
        input_df = pd.DataFrame({
            'Symptom': [symp_enc],
            'Age': [age],
            'Gender': [gen_enc],
            'Weight': [weight]
        })
        
        # Predict
        drug_pred = drug_model.predict(input_df)[0]
        drug_name = drug_encoder.inverse_transform([drug_pred])[0]
        
        risk_pred = risk_model.predict(input_df)[0]
        risk_level = risk_encoder.inverse_transform([risk_pred])[0]
        
        side_pred = side_model.predict(input_df)[0]
        side_effect = side_encoder.inverse_transform([side_pred])[0]
        
        # Format Risk display
        if risk_level == "Low":
            risk_class = "risk-low"
        elif risk_level == "Moderate":
            risk_class = "risk-moderate"
        else:
            risk_class = "risk-high"

        # Get precautions for the recommended drug
        precaution = precautions_map.get(drug_name, "No specific precautions listed")

        return jsonify({
            'success': True,
            'drug': drug_name,
            'risk': risk_level,
            'risk_class': risk_class,
            'side_effect': side_effect,
            'precaution': precaution
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
