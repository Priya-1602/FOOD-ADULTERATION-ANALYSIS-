from flask import Flask, render_template, request, jsonify
from datetime import datetime
import json
from product_info import (
    get_product_info,
    get_category_info,
    get_adulteration_info,
    get_storage_recommendations,
    get_nutritional_info
)
import requests

app = Flask(__name__)

# Predefined database of common food adulterants
ADULTERATION_DB = {
    'melamine': {
        'risk_level': 'high',
        'health_risks': ['Kidney damage', 'Urinary tract issues', 'Cancer risk'],
        'safe_limit': 2.5,  # mg/kg
        'alternatives': ['Organic milk', 'Certified dairy products'],
        'why_used': 'Used to artificially increase protein content in milk and dairy products',
        'alternative_ingredients': {
            'milk': ['Soy milk', 'Almond milk', 'Oat milk'],
            'dairy': ['Plant-based cheese', 'Coconut yogurt', 'Cashew cream']
        }
    },
    'formalin': {
        'risk_level': 'high',
        'health_risks': ['Cancer risk', 'Respiratory issues', 'Skin irritation'],
        'safe_limit': 0,  # Should not be present
        'alternatives': ['Fresh fish', 'Properly preserved food'],
        'why_used': 'Used as a preservative to extend shelf life of fish and meat products',
        'alternative_ingredients': {
            'fish': ['Fresh fish', 'Frozen fish', 'Canned fish in water'],
            'meat': ['Fresh meat', 'Frozen meat', 'Vacuum-sealed meat']
        }
    },
    'gypsum': {
        'risk_level': 'high',
        'health_risks': ['Kidney stones', 'Digestive issues', 'Mineral imbalance'],
        'safe_limit': 0,  # Should not be present
        'alternatives': ['Pure spices', 'Certified food products'],
        'why_used': 'Used to increase weight and improve appearance of food products',
        'alternative_ingredients': {
            'spices': ['Pure ground spices', 'Whole spices'],
            'flour': ['Pure wheat flour', 'Certified flour']
        }
    },
    'synthetic colors': {
        'risk_level': 'moderate',
        'health_risks': ['Allergic reactions', 'Hyperactivity in children'],
        'safe_limit': 100,  # mg/kg
        'alternatives': ['Natural food colors', 'Uncolored food items'],
        'why_used': 'Used to enhance visual appeal and make food more attractive',
        'alternative_ingredients': {
            'colors': ['Turmeric', 'Beetroot powder', 'Spirulina', 'Annatto']
        }
    },
    'borax': {
        'risk_level': 'high',
        'health_risks': ['Kidney damage', 'Liver issues', 'Reproductive problems'],
        'safe_limit': 0,  # Should not be present
        'alternatives': ['Natural preservatives', 'Fresh food'],
        'why_used': 'Used as a preservative and to improve texture in meat products',
        'alternative_ingredients': {
            'preservatives': ['Citric acid', 'Vinegar', 'Salt', 'Natural antioxidants']
        }
    },
    'metanil yellow': {
        'risk_level': 'high',
        'health_risks': ['Cancer risk', 'Liver damage', 'Kidney issues'],
        'safe_limit': 0,  # Should not be present
        'alternatives': ['Natural yellow spices', 'Uncolored food items'],
        'why_used': 'Used to enhance yellow color in spices and sweets',
        'alternative_ingredients': {
            'spices': ['Turmeric', 'Saffron', 'Natural yellow food coloring']
        }
    },
    'starch': {
        'risk_level': 'low',
        'health_risks': ['Digestive issues', 'Allergic reactions'],
        'safe_limit': 5,  # percentage
        'alternatives': ['Pure milk', 'Authentic dairy products'],
        'why_used': 'Used to increase volume and thickness in milk products',
        'alternative_ingredients': {
            'thickeners': ['Cornstarch', 'Arrowroot powder', 'Tapioca starch']
        }
    },
    'water': {
        'risk_level': 'low',
        'health_risks': ['Diluted nutrients', 'Reduced quality'],
        'safe_limit': 10,  # percentage
        'alternatives': ['Pure milk', 'Authentic dairy products'],
        'why_used': 'Used to increase volume and reduce production costs',
        'alternative_ingredients': {
            'dairy': ['Full-fat milk', 'Cream', 'Evaporated milk']
        }
    }
}

def calculate_risk_score(adulteration_type, percentage, expiry_date):
    # Risk score is now determined solely by percentage thresholds
    if percentage < 30:
        return 20  # Safe to use
    elif percentage > 60:
        return 80  # High risk
    else:
        return 50  # Moderate risk

# Add GROQ API configuration
GROQ_API_KEY = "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"
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"  # Define model name as a constant

def generate_analysis(food_item, food_category, adulteration_type, percentage, expiry_date):
    try:
        # Prepare the prompt for Groq API
        prompt = f"""Analyze the following food item for adulteration and provide a comprehensive analysis:

Food Item: {food_item}
Category: {food_category}
Adulteration Type: {adulteration_type}
Adulteration Percentage: {percentage}%
Expiry Date: {expiry_date}

Please provide a detailed analysis in HTML format with the following sections, each with distinct styling. Use only pure HTML without any PHP, template code, or programming logic:

1. Risk Assessment Section (use 'risk-score-section' class):
<div class='analysis-section risk-score-section'>
<h3 style='color: #e74c3c;'>Risk Assessment</h3>
<div class='risk-details'>
<p><strong>Risk Score:</strong> <span class='risk-score'>[calculated score]</span></p>
<p><strong>Safety Status:</strong> <span class='safety-status [status-class]'>[status text]</span></p>
</div>
</div>

2. Food Details Section (use 'details-section' class):
<div class='analysis-section details-section'>
<h3 style='color: #3498db;'>Food Details</h3>
<div class='food-details'>
<p><strong>Food Item:</strong> {food_item}</p>
<p><strong>Category:</strong> {food_category}</p>
<p><strong>Adulteration Type:</strong> {adulteration_type}</p>
<p><strong>Adulteration Percentage:</strong> {percentage}%</p>
<p><strong>Expiry Status:</strong> <span class='expiry-status [status-class]'>[status text]</span></p>
</div>
</div>

3. Health Risks Section (use 'health-section' class):
<div class='analysis-section health-section'>
<h3 style='color: #e67e22;'>Health Risks</h3>
<ul class='health-risks-list'>
<li>[Risk 1]</li>
<li>[Risk 2]</li>
<li>[Risk 3]</li>
</ul>
</div>

4. Safety Limits Section (use 'limits-section' class):
<div class='analysis-section limits-section'>
<h3 style='color: #2ecc71;'>Safety Limits</h3>
<div class='safety-limits'>
<p><strong>Safe Consumption Limit:</strong> [limit value]%</p>
<p><strong>Current Status:</strong> <span class='limit-status [status-class]'>[status text]</span></p>
</div>
</div>

5. Adulteration Information Section (use 'adulteration-info-section' class):
<div class='analysis-section adulteration-info-section'>
<h3 style='color: #9b59b6;'>Adulteration Information</h3>
<div class='adulteration-details'>
<p><strong>Why Used:</strong> [reason]</p>
<p><strong>Detection Method:</strong> [method]</p>
<p><strong>Prevention:</strong> [prevention measures]</p>
</div>
</div>

6. Alternative Ingredients Section (use 'alternatives-section' class):
<div class='analysis-section alternatives-section'>
<h3 style='color: #1abc9c;'>Alternative Ingredients</h3>
<ul class='alternatives-list'>
<li>[Alternative 1]</li>
<li>[Alternative 2]</li>
<li>[Alternative 3]</li>
</ul>
</div>

Use the following styling guidelines:
- Each section should have a distinct background color and border
- Headings should be prominent and color-coded
- Use appropriate icons for different types of information
- Include visual indicators for risk levels
- Ensure proper spacing between sections
- Use consistent font styles and sizes
- Add hover effects for interactive elements

Important formatting rules:
1. Use only pure HTML without any PHP, template code, or programming logic
2. Format all percentages with the % symbol (e.g., "25%" not "25")
3. Do not include any markdown code block indicators (```)
4. Do not include any HTML comments
5. Ensure all HTML tags are properly closed
6. Use proper HTML entities for special characters
7. Replace all placeholder text (in square brackets) with actual content
8. Use appropriate status classes:
   - For safety status: 'safe', 'warning', or 'danger'
   - For expiry status: 'success', 'warning', or 'danger'
   - For limit status: 'within-limits' or 'exceeded-limits'

Format the response as a complete HTML structure that can be directly inserted into the page. The response should be pure HTML without any programming logic or template code."""

        # Make API call to Groq
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": GROQ_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": """You are a food safety expert analyzing food adulteration. 
                    Provide detailed analysis in HTML format with appropriate sections and styling.
                    Use only pure HTML without any PHP, template code, or programming logic.
                    Replace all placeholder text with actual content.
                    Format all percentages with the % symbol.
                    Use appropriate status classes for different conditions.
                    Ensure all HTML is properly formatted and valid."""
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 2000
        }

        response = requests.post(GROQ_API_URL, headers=headers, json=data)
        response_data = response.json()

        if response.status_code != 200:
            error_message = f"GROQ API error: {response_data.get('error', 'Unknown error')}"
            print(error_message)  # Print to server logs
            return {
                'error': error_message,
                'risk_score': 0,
                'safety_status': 'Error',
                'status_class': 'danger',
                'analysis': f'<div class="alert alert-danger">Error analyzing food item: {error_message}</div>',
                'adulteration_name': adulteration_type,
                'adulteration_percentage': percentage,
                'expiry_status': 'Unknown',
                'expiry_class': 'danger',
                'days_to_expiry': 0
            }

        # Extract the analysis from the API response
        analysis = response_data['choices'][0]['message']['content']

        # Calculate risk score based on percentage thresholds
        risk_score = calculate_risk_score(adulteration_type, percentage, expiry_date)
        
        # Determine safety status based on percentage thresholds only
        if percentage < 30:
            safety_status = "Safe to Use"
            status_class = "safe"
        elif percentage > 60:
            safety_status = "High Risk"
            status_class = "danger"
        else:
            safety_status = "Moderate Risk"
            status_class = "warning"

        # Calculate days to expiry
        days_to_expiry = (datetime.strptime(expiry_date, '%Y-%m-%d') - datetime.now()).days
        
        # Generate expiry status
        if days_to_expiry < 0:
            expiry_status = "Expired"
            expiry_class = "danger"
        elif days_to_expiry < 7:
            expiry_status = "Expiring Soon"
            expiry_class = "warning"
        else:
            expiry_status = "Valid"
            expiry_class = "success"

        return {
            'risk_score': risk_score,
            'safety_status': safety_status,
            'status_class': status_class,
            'analysis': analysis,
            'adulteration_name': adulteration_type,
            'adulteration_percentage': percentage,
            'expiry_status': expiry_status,
            'expiry_class': expiry_class,
            'days_to_expiry': days_to_expiry
        }
    except Exception as e:
        print(f"Error in generate_analysis: {str(e)}")
        raise

# In-memory storage for test history (in a real application, this would be a database)
TEST_HISTORY = []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analysis')
def analysis_page():
    return render_template('analysis.html')

@app.route('/visualization')
def visualization_page():
    return render_template('visualization.html')

@app.route('/dashboard')
def dashboard():
    # Calculate summary statistics
    total_tests = len(TEST_HISTORY)
    safe_items = sum(1 for test in TEST_HISTORY if test['risk_score'] < 30)
    warning_items = sum(1 for test in TEST_HISTORY if 30 <= test['risk_score'] < 70)
    danger_items = sum(1 for test in TEST_HISTORY if test['risk_score'] >= 70)
    
    # Prepare summary data
    summary = {
        'total_tests': total_tests,
        'safe_items': safe_items,
        'warning_items': warning_items,
        'danger_items': danger_items,
        'risk_distribution': {
            'labels': ['Low Risk', 'Moderate Risk', 'High Risk'],
            'data': [safe_items, warning_items, danger_items]
        },
        'adulteration_types': {
            'labels': ['Melamine', 'Formalin', 'Synthetic Colors', 'Borax', 'Metanil Yellow', 'Starch', 'Water'],
            'data': [15, 25, 20, 10, 15, 8, 7]
        },
        'monthly_trends': {
            'labels': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            'data': [30, 35, 40, 38, 42, 45]
        }
    }
    
    # Get recent test history
    history = sorted(TEST_HISTORY, key=lambda x: x['timestamp'], reverse=True)[:10]
    
    return render_template('dashboard.html', summary=summary, history=history)

@app.route('/api/test-details/<test_id>')
def test_details(test_id):
    # Find the test in history
    test = next((t for t in TEST_HISTORY if t['id'] == test_id), None)
    
    if not test:
        return jsonify({'error': 'Test not found'}), 404
    
    # Generate HTML for test details
    html = f"""
    <div class="test-details-section">
        <h5>Test Information</h5>
        <p><strong>Food Item:</strong> {test['food_item']}</p>
        <p><strong>Category:</strong> {test['food_category']}</p>
        <p><strong>Test Date:</strong> {test['date']}</p>
        <p><strong>Adulteration Type:</strong> {test['adulteration_name']}</p>
        <p><strong>Adulteration Percentage:</strong> {test['adulteration_percentage']}%</p>
    </div>
    
    <div class="test-details-section">
        <h5>Risk Assessment</h5>
        <p><strong>Risk Score:</strong> {test['risk_score']}</p>
        <p><strong>Safety Status:</strong> <span class="status-badge {test['status_class']}">{test['safety_status']}</span></p>
        <p><strong>Expiry Status:</strong> <span class="status-badge {test['expiry_class']}">{test['expiry_status']}</span></p>
    </div>
    
    <div class="test-details-section">
        <h5>Health Risks</h5>
        <ul>
            {chr(10).join(['<li>' + risk + '</li>' for risk in test['health_risks']])}
        </ul>
    </div>
    
    <div class="test-details-section">
        <h5>Safety Limits</h5>
        <p><strong>Safe Consumption Limit:</strong> {test['safe_limit']}%</p>
        <p><strong>Current Status:</strong> {'Within' if test['adulteration_percentage'] <= test['safe_limit'] else 'Above'} safe limits</p>
    </div>
    
    <div class="test-details-section">
        <h5>Alternative Products</h5>
        <ul>
            {chr(10).join(['<li>' + alt + '</li>' for alt in test['alternatives']])}
        </ul>
    </div>
    """
    
    if test['recipes']:
        html += f"""
        <div class="test-details-section">
            <h5>Suggested Recipes</h5>
            <div class="recipe-cards">
                {chr(10).join([f'''
                <div class="recipe-card">
                    <h4>{recipe['name']}</h4>
                    <div class="recipe-ingredients">
                        <h5>Ingredients:</h5>
                        <ul>
                            {chr(10).join(['<li>' + ingredient + '</li>' for ingredient in recipe['ingredients']])}
                        </ul>
                    </div>
                    <div class="recipe-instructions">
                        <h5>Instructions:</h5>
                        <p>{recipe['instructions']}</p>
                    </div>
                </div>''' for recipe in test['recipes']])}
            </div>
        </div>
        """
    
    return jsonify({'html': html})

@app.route('/api/analyze', methods=['POST'])
def analyze_food():
    try:
        data = request.get_json()
        food_item = data.get('food_item')
        food_category = data.get('food_category')
        expiry_date = data.get('expiry_date')
        adulteration_name = data.get('adulteration_name')
        adulteration_percentage = data.get('adulteration_percentage')
        other_description = data.get('other_description')
        
        if not all([food_item, food_category, expiry_date, adulteration_name]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Handle "Other" category with natural language description
        if adulteration_name.lower() == 'other' and other_description:
            # Prepare the prompt for GROQ API
            prompt = f"""Analyze the following food item description for potential adulteration:

Food Item: {food_item}
Category: {food_category}
Description: {other_description}
Expiry Date: {expiry_date}

Please provide a detailed analysis in JSON format with the following structure:
{{
    "risk_score": [0-100],
    "safety_status": ["Low Risk" | "Moderate Risk" | "High Risk"],
    "status_class": ["safe" | "warning" | "danger"],
    "analysis": {{
        "risk_assessment": {{
            "score": [0-100],
            "status": ["Low Risk" | "Moderate Risk" | "High Risk"],
            "explanation": "Detailed explanation of the risk assessment"
        }},
        "food_details": {{
            "item": "{food_item}",
            "category": "{food_category}",
            "description": "{other_description}",
            "expiry_status": ["Valid" | "Expiring Soon" | "Expired"]
        }},
        "health_risks": [
            "List of potential health risks"
        ],
        "safety_limits": {{
            "limit": "Safe consumption limit",
            "status": ["Within Limits" | "Exceeded Limits"]
        }},
        "adulteration_info": {{
            "type": "Identified adulteration type",
            "why_used": "Reason for adulteration",
            "detection_method": "How to detect",
            "prevention": "How to prevent"
        }},
        "alternatives": [
            "List of safer alternatives"
        ]
    }},
    "adulteration_name": "Identified adulteration type",
    "adulteration_percentage": [estimated percentage or null],
    "expiry_status": ["Valid" | "Expiring Soon" | "Expired"],
    "expiry_class": ["success" | "warning" | "danger"],
    "days_to_expiry": [number of days]
}}

Make sure to:
1. Analyze the description carefully to identify potential adulteration
2. Provide a risk score based on the severity of the issue
3. Include specific health risks and safety recommendations
4. Suggest practical alternatives
5. Format all percentages with numbers (e.g., 25 not "25%")
6. Use appropriate status classes and labels"""

            # Call GROQ API
            headers = {
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": GROQ_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a food safety expert analyzing food adulteration based on descriptions. Provide detailed analysis in JSON format."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 2000
            }
            
            response = requests.post(GROQ_API_URL, headers=headers, json=payload)
            
            if response.status_code != 200:
                print(f"GROQ API Error: Status Code {response.status_code}, Response: {response.text}")
                return jsonify({'error': 'Failed to analyze food item'}), 500
            
            # Parse the response from GROQ API
            groq_response = response.json()
            analysis_content = groq_response['choices'][0]['message']['content']
            
            try:
                analysis_data = json.loads(analysis_content)
                return jsonify(analysis_data)
            except json.JSONDecodeError:
                # If the response is not valid JSON, try to extract JSON from the text
                import re
                json_match = re.search(r'\{.*\}', analysis_content, re.DOTALL)
                if json_match:
                    analysis_data = json.loads(json_match.group())
                    return jsonify(analysis_data)
                else:
                    return jsonify({'error': 'Invalid response format from AI'}), 500
        
        # Handle regular analysis with percentage
        else:
            analysis_result = generate_analysis(
                food_item,
                food_category,
                adulteration_name,
                float(adulteration_percentage or 0),
                expiry_date
            )
            
            # Add test to history
            test_data = {
                'id': str(len(TEST_HISTORY) + 1),
                'timestamp': datetime.now(),
                'date': datetime.now().strftime('%Y-%m-%d %H:%M'),
                'food_item': food_item,
                'food_category': food_category,
                'adulteration_name': adulteration_name,
                'adulteration_percentage': float(adulteration_percentage or 0),
                'risk_score': analysis_result['risk_score'],
                'safety_status': analysis_result['safety_status'],
                'status_class': analysis_result['status_class'],
                'expiry_status': analysis_result['expiry_status'],
                'expiry_class': analysis_result['expiry_class']
            }
            TEST_HISTORY.append(test_data)
            
            return jsonify(analysis_result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/statistics')
def get_statistics():
    # In a real application, this would come from a database
    return jsonify({
        'adulteration_types': {
            'labels': ['Melamine', 'Formalin', 'Synthetic Colors', 'Borax', 'Metanil Yellow', 'Starch', 'Water'],
            'data': [15, 25, 20, 10, 15, 8, 7]
        },
        'risk_levels': {
            'labels': ['Low Risk', 'Moderate Risk', 'High Risk'],
            'data': [40, 35, 25]
        },
        'food_categories': {
            'labels': ['Dairy', 'Meat', 'Grains', 'Vegetables', 'Fruits', 'Spices', 'Beverages'],
            'data': [20, 15, 25, 10, 15, 8, 7]
        },
        'monthly_trends': {
            'labels': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            'data': [30, 35, 40, 38, 42, 45]
        }
    })

@app.route('/detailed-analysis/<food_item>')
def detailed_analysis(food_item):
    # In a real application, you would fetch this data from a database
    # For now, we'll use sample data
    analysis_data = {
        'food_item': food_item,
        'risk_distribution': {
            'labels': ['Low Risk', 'Moderate Risk', 'High Risk'],
            'data': [40, 35, 25]
        },
        'adulteration_types': {
            'labels': ['Melamine', 'Formalin', 'Synthetic Colors', 'Borax', 'Metanil Yellow', 'Starch', 'Water'],
            'data': [15, 25, 20, 10, 15, 8, 7]
        },
        'monthly_trends': {
            'labels': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            'data': [30, 35, 40, 38, 42, 45]
        }
    }
    return render_template('detailed_analysis.html', analysis_data=analysis_data)

@app.route('/detection')
def detection_page():
    return render_template('detection.html')

@app.route('/api/detection-guide', methods=['POST'])
def get_detection_guide():
    try:
        data = request.get_json()
        food_item = data.get('food_item')
        adulterant = data.get('adulterant')
        adulteration_percentage = data.get('adulteration_percentage') # Get percentage
        
        if not all([food_item, adulterant]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Determine risk level based on percentage (still needed for the percentage ranges, but won't be explicitly named in instructions)
        risk_level_percentage_info = ""
        if adulteration_percentage is not None:
            try:
                percentage = float(adulteration_percentage)
                if percentage < 30:
                    risk_level_percentage_info = "(<30% adulteration)"
                elif percentage > 60:
                    risk_level_percentage_info = "(>60% adulteration)"
                else:
                    risk_level_percentage_info = "(30-60% adulteration)"
            except ValueError:
                pass # Handle cases where percentage is not a valid number

        # Define the JSON structure separately to avoid f-string backslash issues
        json_structure = """
{{
    "materials": ["List of required materials"],
    "steps": ["Step-by-step detection procedure"],
    "tips": ["Tips for accurate results"],
    "warnings": ["Safety warnings and precautions"],
    "interpretation": ["How to interpret the results"]
}}
"""

        # Prepare the prompt for GROQ API using f-string for variables and inserting json_structure
        prompt = f"""Generate a detailed guide for detecting {adulterant} in {food_item}. 
Include specific examples of visual indicators observed during the detection process for {adulterant} in {food_item}, and provide detailed explanations of how these visual reactions relate to estimated corresponding adulteration percentage ranges (e.g., <30%, 30-60%, >60%).

For example, describe the reaction and then state the associated percentage range clearly, like:
IF YOU OBSERVE [Specific Visual Reaction for {food_item} and {adulterant}] - This reaction typically indicates an adulteration level between [Estimated Percentage Range]%.\n\nFocus on providing clear and detailed connections between the visual observation and the percentage range.\n\nThe response should be in JSON format with the following structure:
{json_structure}

Make sure the instructions are clear, practical, and safe to follow.\nInclude specific measurements, time durations, and visual indicators where applicable.\nIntegrate the visual indicator examples and their percentage explanations naturally within the steps or interpretation sections."""
        
        # Call GROQ API
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": GROQ_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a food safety expert providing detailed detection guides for food adulterants."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 2000
        }
        
        response = requests.post(GROQ_API_URL, headers=headers, json=payload)
        
        if response.status_code != 200:
            print(f"GROQ API Error: Status Code {response.status_code}, Response: {response.text}")
            return jsonify({'error': 'Failed to generate detection guide'}), 500
        
        # Parse the response from GROQ API
        groq_response = response.json()
        guide_content = groq_response['choices'][0]['message']['content']
        
        # Parse the JSON content from the response
        try:
            guide_data = json.loads(guide_content)
            # Optionally add the percentage info back to the JSON if needed for frontend display outside instructions
            if adulteration_percentage is not None:
                 guide_data['adulteration_percentage_info'] = f"{adulteration_percentage}% adulteration {risk_level_percentage_info}"

            return jsonify(guide_data)
        except json.JSONDecodeError:
            # If the response is not valid JSON, try to extract JSON from the text
            import re
            json_match = re.search(r'\{.*\}', guide_content, re.DOTALL)
            if json_match:
                guide_data = json.loads(json_match.group())
                 # Optionally add the percentage info back
                if adulteration_percentage is not None:
                     guide_data['adulteration_percentage_info'] = f"{adulteration_percentage}% adulteration {risk_level_percentage_info}"
                return jsonify(guide_data)
            else:
                return jsonify({'error': 'Invalid response format from AI'}), 500
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/home-detection-guide', methods=['POST'])
def get_home_detection_guide():
    try:
        data = request.get_json()
        query = data.get('query')

        if not query:
            return jsonify({'error': 'Missing query'}), 400
        
        # Define the JSON structure separately to avoid f-string backslash issues
        json_structure = """
{{
    "materials": ["List of household items needed"],
    "steps": ["Step-by-step detection procedure using household items"],
    "tips": ["Tips for accurate results at home"],
    "warnings": ["Safety warnings and precautions"],
    "interpretation": ["How to interpret the results at home"]
}}
"""

        # Prepare the prompt for GROQ API using f-string for variables and inserting json_structure
        prompt = f"""Generate a detailed home-based detection guide for the following question: {query}\nFocus on using common household items and simple methods.\n\nInclude practical examples of visual indicators you might observe during this home detection process and provide detailed explanations of how these visual reactions relate to estimated corresponding adulteration percentage ranges (e.g., <30%, 30-60%, >60%). Use clear and easy-to-understand terms suitable for home users.\n\nFor example, describe the home-based visual sign and then state the associated percentage range clearly, like:\nIF YOU SEE [Home-based Visual Sign] - This indicates an estimated adulteration level between [Estimated Percentage Range]%.\n\nFocus on providing clear and detailed connections between the visual observation and the percentage range for home users.\n\nThe response should be in JSON format with the following structure:\n{json_structure}

Make sure the instructions are clear, practical, and safe to follow at home.\nInclude specific measurements, time durations, and visual indicators where applicable.\nIntegrate the visual indicator examples and their percentage explanations naturally within the steps or interpretation sections."""
        
        # Call GROQ API
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": GROQ_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a food safety expert providing detailed home-based detection guides for food adulterants using common household items."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 2000
        }
        
        response = requests.post(GROQ_API_URL, headers=headers, json=payload)
        
        if response.status_code != 200:
            print(f"GROQ API Error: Status Code {response.status_code}, Response: {response.text}")
            return jsonify({'error': 'Failed to generate home detection guide'}), 500
        
        # Parse the response from GROQ API
        groq_response = response.json()
        guide_content = groq_response['choices'][0]['message']['content']
        
        # Parse the JSON content from the response
        try:
            guide_data = json.loads(guide_content)
            return jsonify(guide_data)
        except json.JSONDecodeError:
            # If the response is not valid JSON, try to extract JSON from the text
            import re
            json_match = re.search(r'\{.*\}', guide_content, re.DOTALL)
            if json_match:
                guide_data = json.loads(json_match.group())
                return jsonify(guide_data)
            else:
                return jsonify({'error': 'Invalid response format from AI'}), 500
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)