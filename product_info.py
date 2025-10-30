import requests
from datetime import datetime
import json
import os

# Product categories and their common adulterants
PRODUCT_CATEGORIES = {
    'dairy': {
        'common_adulterants': ['water', 'starch', 'urea', 'detergent', 'formalin'],
        'safe_limits': {
            'water': 5,
            'starch': 2,
            'urea': 0,
            'detergent': 0,
            'formalin': 0
        },
        'storage_conditions': 'Refrigerate at 2-4°C',
        'shelf_life': '7-10 days after opening'
    },
    'meat': {
        'common_adulterants': ['formalin', 'borax', 'dyes', 'water'],
        'safe_limits': {
            'formalin': 0,
            'borax': 0,
            'dyes': 0,
            'water': 3
        },
        'storage_conditions': 'Refrigerate at 0-4°C',
        'shelf_life': '2-3 days'
    },
    'vegetables': {
        'common_adulterants': ['pesticides', 'wax', 'dyes', 'formalin'],
        'safe_limits': {
            'pesticides': 0.01,
            'wax': 0,
            'dyes': 0,
            'formalin': 0
        },
        'storage_conditions': 'Store in cool, dry place',
        'shelf_life': '3-7 days'
    },
    'fruits': {
        'common_adulterants': ['wax', 'dyes', 'calcium carbide', 'ethylene'],
        'safe_limits': {
            'wax': 0,
            'dyes': 0,
            'calcium_carbide': 0,
            'ethylene': 0
        },
        'storage_conditions': 'Store in cool, dry place',
        'shelf_life': '3-7 days'
    },
    'grains': {
        'common_adulterants': ['stones', 'dust', 'insects', 'fungi'],
        'safe_limits': {
            'stones': 0,
            'dust': 0.5,
            'insects': 0,
            'fungi': 0
        },
        'storage_conditions': 'Store in cool, dry place',
        'shelf_life': '6-12 months'
    },
    'spices': {
        'common_adulterants': ['sawdust', 'brick powder', 'artificial colors', 'starch'],
        'safe_limits': {
            'sawdust': 0,
            'brick_powder': 0,
            'artificial_colors': 0,
            'starch': 2
        },
        'storage_conditions': 'Store in airtight container',
        'shelf_life': '1-2 years'
    }
}

# Product-specific information
PRODUCT_INFO = {
    'milk': {
        'category': 'dairy',
        'description': 'A nutrient-rich liquid food produced by mammals',
        'nutritional_value': {
            'protein': '3.3g per 100ml',
            'fat': '3.6g per 100ml',
            'calcium': '120mg per 100ml'
        },
        'storage_tips': 'Keep refrigerated, consume within 7 days of opening',
        'quality_indicators': [
            'White color',
            'Smooth texture',
            'Fresh smell',
            'No lumps or curdling'
        ]
    },
    'chicken': {
        'category': 'meat',
        'description': 'Poultry meat from domestic fowl',
        'nutritional_value': {
            'protein': '31g per 100g',
            'fat': '3.6g per 100g',
            'iron': '1.5mg per 100g'
        },
        'storage_tips': 'Keep refrigerated, consume within 2-3 days',
        'quality_indicators': [
            'Pink color',
            'Firm texture',
            'No foul odor',
            'No discoloration'
        ]
    },
    'rice': {
        'category': 'grains',
        'description': 'Edible starchy cereal grain',
        'nutritional_value': {
            'carbohydrates': '28g per 100g',
            'protein': '2.6g per 100g',
            'fiber': '0.4g per 100g'
        },
        'storage_tips': 'Store in airtight container in cool, dry place',
        'quality_indicators': [
            'Clean grains',
            'No insects',
            'No musty smell',
            'No discoloration'
        ]
    }
}

def get_product_info(product_name):
    """Get detailed information about a product."""
    product_name = product_name.lower()
    
    # Check if product exists in our database
    if product_name in PRODUCT_INFO:
        return PRODUCT_INFO[product_name]
    
    # If not in database, try to fetch from external API
    try:
        # This is a mock API call - in a real application, you would use a real API
        # For example, you could use the USDA Food Database API or similar
        response = requests.get(f'https://api.example.com/food/{product_name}')
        if response.status_code == 200:
            data = response.json()
            return {
                'category': data.get('category', 'unknown'),
                'description': data.get('description', 'No description available'),
                'nutritional_value': data.get('nutrition', {}),
                'storage_tips': data.get('storage', 'No storage information available'),
                'quality_indicators': data.get('quality_indicators', [])
            }
    except:
        pass
    
    # If API call fails, return basic information
    return {
        'category': 'unknown',
        'description': 'Product information not available',
        'nutritional_value': {},
        'storage_tips': 'Please check product packaging for storage instructions',
        'quality_indicators': []
    }

def get_category_info(category):
    """Get information about a product category."""
    return PRODUCT_CATEGORIES.get(category.lower(), {
        'common_adulterants': [],
        'safe_limits': {},
        'storage_conditions': 'Check product packaging',
        'shelf_life': 'Check product packaging'
    })

def get_adulteration_info(adulterant):
    """Get detailed information about an adulterant."""
    adulterant = adulterant.lower()
    
    # Common adulterants and their effects
    adulterants = {
        'water': {
            'description': 'Added to increase volume',
            'health_risks': ['Diluted nutrients', 'Reduced quality'],
            'detection_method': 'Specific gravity measurement',
            'prevention': 'Buy from trusted sources'
        },
        'formalin': {
            'description': 'Used as a preservative',
            'health_risks': ['Cancer risk', 'Respiratory issues'],
            'detection_method': 'Formalin test kit',
            'prevention': 'Check for chemical smell'
        },
        'starch': {
            'description': 'Added to increase thickness',
            'health_risks': ['Digestive issues'],
            'detection_method': 'Iodine test',
            'prevention': 'Check for unnatural thickness'
        },
        'gypsum': {
            'description': 'Used to increase weight and improve appearance',
            'health_risks': ['Kidney stones', 'Digestive issues', 'Mineral imbalance'],
            'detection_method': 'Chemical analysis or specific gravity test',
            'prevention': 'Buy from certified sources, check for unusual texture'
        },
        'melamine': {
            'description': 'Added to artificially increase protein content',
            'health_risks': ['Kidney damage', 'Urinary tract issues', 'Cancer risk'],
            'detection_method': 'Laboratory protein test',
            'prevention': 'Buy from trusted brands, check for certification'
        },
        'borax': {
            'description': 'Used as a preservative and to improve texture',
            'health_risks': ['Kidney damage', 'Liver issues', 'Reproductive problems'],
            'detection_method': 'Chemical analysis',
            'prevention': 'Avoid products with unnaturally long shelf life'
        },
        'metanil yellow': {
            'description': 'Used to enhance yellow color',
            'health_risks': ['Cancer risk', 'Liver damage', 'Kidney issues'],
            'detection_method': 'Color test or chemical analysis',
            'prevention': 'Check for unnaturally bright colors'
        },
        'urea': {
            'description': 'Added to increase protein content',
            'health_risks': ['Kidney damage', 'Digestive issues'],
            'detection_method': 'Chemical analysis',
            'prevention': 'Buy from certified sources'
        },
        'detergent': {
            'description': 'Added to increase foam and volume',
            'health_risks': ['Digestive issues', 'Skin irritation'],
            'detection_method': 'Foam test or chemical analysis',
            'prevention': 'Check for excessive foaming'
        },
        'pesticides': {
            'description': 'Residues from agricultural use',
            'health_risks': ['Neurological issues', 'Cancer risk', 'Hormonal disruption'],
            'detection_method': 'Chemical analysis',
            'prevention': 'Buy organic or certified products'
        },
        'wax': {
            'description': 'Used to improve appearance and shelf life',
            'health_risks': ['Digestive issues', 'Allergic reactions'],
            'detection_method': 'Visual inspection or chemical analysis',
            'prevention': 'Check for unnaturally shiny surface'
        },
        'dyes': {
            'description': 'Used to enhance color',
            'health_risks': ['Allergic reactions', 'Hyperactivity in children'],
            'detection_method': 'Color test or chemical analysis',
            'prevention': 'Check for unnaturally bright colors'
        },
        'calcium carbide': {
            'description': 'Used for artificial ripening',
            'health_risks': ['Neurological issues', 'Digestive problems'],
            'detection_method': 'Chemical analysis',
            'prevention': 'Buy naturally ripened fruits'
        },
        'ethylene': {
            'description': 'Used for artificial ripening',
            'health_risks': ['Respiratory issues', 'Allergic reactions'],
            'detection_method': 'Chemical analysis',
            'prevention': 'Buy naturally ripened fruits'
        },
        'stones': {
            'description': 'Added to increase weight',
            'health_risks': ['Dental damage', 'Digestive issues'],
            'detection_method': 'Visual inspection',
            'prevention': 'Buy from trusted sources'
        },
        'dust': {
            'description': 'Contamination during processing',
            'health_risks': ['Respiratory issues', 'Allergic reactions'],
            'detection_method': 'Visual inspection',
            'prevention': 'Check for cleanliness'
        },
        'insects': {
            'description': 'Contamination during storage',
            'health_risks': ['Digestive issues', 'Allergic reactions'],
            'detection_method': 'Visual inspection',
            'prevention': 'Check for proper storage'
        },
        'fungi': {
            'description': 'Growth due to improper storage',
            'health_risks': ['Liver damage', 'Cancer risk'],
            'detection_method': 'Visual inspection',
            'prevention': 'Check for proper storage conditions'
        },
        'sawdust': {
            'description': 'Added to increase volume',
            'health_risks': ['Digestive issues', 'Respiratory problems'],
            'detection_method': 'Visual inspection or chemical analysis',
            'prevention': 'Buy from trusted sources'
        },
        'brick powder': {
            'description': 'Added to increase weight',
            'health_risks': ['Digestive issues', 'Internal damage'],
            'detection_method': 'Visual inspection or chemical analysis',
            'prevention': 'Buy from certified sources'
        },
        'artificial colors': {
            'description': 'Used to enhance appearance',
            'health_risks': ['Allergic reactions', 'Hyperactivity'],
            'detection_method': 'Color test or chemical analysis',
            'prevention': 'Check for unnaturally bright colors'
        }
    }
    
    # Try to get information from the database
    if adulterant in adulterants:
        return adulterants[adulterant]
    
    # If not found, try to fetch from API
    try:
        # This is a mock API call - in a real application, you would use a real API
        # For example, you could use a food safety database API
        response = requests.get(f'https://api.example.com/adulterants/{adulterant}')
        if response.status_code == 200:
            data = response.json()
            return {
                'description': data.get('description', 'Unknown adulterant'),
                'health_risks': data.get('health_risks', ['Unknown health risks']),
                'detection_method': data.get('detection_method', 'Laboratory testing required'),
                'prevention': data.get('prevention', 'Buy from trusted sources')
            }
    except:
        pass
    
    # If not found in database or API, return generic information
    return {
        'description': 'Unknown adulterant',
        'health_risks': ['Unknown health risks'],
        'detection_method': 'Laboratory testing required',
        'prevention': 'Buy from trusted sources'
    }

def get_storage_recommendations(product_name, category):
    """Get storage recommendations for a product."""
    product_info = get_product_info(product_name)
    category_info = get_category_info(category)
    
    return {
        'temperature': category_info['storage_conditions'],
        'shelf_life': category_info['shelf_life'],
        'specific_tips': product_info.get('storage_tips', ''),
        'quality_indicators': product_info.get('quality_indicators', [])
    }

def get_nutritional_info(product_name):
    """Get nutritional information for a product."""
    product_info = get_product_info(product_name)
    return product_info.get('nutritional_value', {})