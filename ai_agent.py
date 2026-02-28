import os
from dotenv import load_dotenv
from google import genai

# Load environment variables (like our API key)
load_dotenv()

def analyze_with_negotiator(product_name: str, ingredients: str, user_profile: dict):
    """
    Acts as the Behavioral Nutritionist to translate ingredients and negotiate permission.
    """
    try:
        # Initialize the NEW Gemini client
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        
        # This is the "Brain" of our MVP - The System Prompt
        prompt = f"""
        You are a Senior Behavioral Nutritionist in India. Your goal is to explain food ingredients to an Indian user in an empathetic, non-shaming tone.
        Avoid "toxic diet culture" language. 

        User Profile:
        - Restrictions: {user_profile.get('restrictions', 'None')}
        - Health Goal: {user_profile.get('goal', 'General Health')}
        - Lifestyle: {user_profile.get('lifestyle', 'General')}

        Product Name: {product_name}
        Raw Ingredients: {ingredients}

        Instructions:
        1. Translate: Pick out 2-3 complex ingredients (like E-numbers, INS codes, or chemical names) and explain them in simple, kitchen-sink terms.
        2. Analyze: How does this food affect their specific health goals?
        3. Negotiate: Give a "Permissive" recommendation. Instead of "Do not eat this," suggest portion control, or pairing it with something else (e.g., protein/fiber) to blunt a blood sugar spike.

        Keep your response concise, friendly, and formatted in short paragraphs.
        """
        
        # Ask the AI to generate the response using the new syntax
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        return response.text
        
    except Exception as e:
        return f"AI Analysis temporarily unavailable. Error: {str(e)}"