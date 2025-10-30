# Food Adulteration Detection System

A modern web application that helps users detect potential food adulteration and track expiry dates using AI-powered analysis.

## Features

- Food adulteration risk analysis
- Expiry date tracking
- Real-time safety status assessment
- Detailed analysis and recommendations
- Modern and responsive user interface

## Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd food-adulteration-detection
```

2. Create a virtual environment (optional but recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install the required packages:
```bash
pip install -r requirements.txt
```

## Running the Application

1. Start the Flask server:
```bash
python app.py
```

2. Open your web browser and navigate to:
```
http://localhost:5000
```

## Usage

1. Enter the food item name in the input field
2. Select the expiry date
3. Click "Analyze" to get the results
4. View the detailed analysis including:
   - Adulteration Risk Score
   - Safety Status
   - Recommendations

## Technology Stack

- Frontend: HTML5, CSS3, JavaScript
- Backend: Python Flask
- AI Analysis: OpenAI API
- UI Framework: Bootstrap 5

## Security Note

The application uses environment variables for sensitive information. Make sure to:
- Never commit API keys to version control
- Use proper security measures in production
- Keep your dependencies updated

## License

This project is licensed under the MIT License - see the LICENSE file for details. 