import os
import functions_framework
from google import genai
from flask import jsonify

# Initialize the Gemini client. 
# In a Google Cloud Function, the API key is retrieved from the 
# environment variable set during deployment (GEMINI_API_KEY).
try:
    # IMPORTANT: The client must be initialized before the function handler
    # for better performance (warm start).
    client = genai.Client()
except Exception as e:
    # Fallback for local testing if the key isn't set
    print(f"Gemini Client initialization error. Ensure GEMINI_API_KEY is set: {e}")

@functions_framework.http
def translate_code(request):
    """
    HTTP Cloud Function that translates code using the Gemini API.
    
    Args:
        request (flask.Request): The request object containing 
                                 'source_code' and 'target_language'.
    Returns:
        A JSON response with the translated code or an error message.
    """
    
    # --- 1. CORS Pre-flight Check (for web clients) ---
    # This is essential if you plan to call this function from a web browser.
    if request.method == 'OPTIONS':
        headers = {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'POST',
            'Access-Control-Allow-Headers': 'Content-Type',
            'Access-Control-Max-Age': '3600'
        }
        return ('', 204, headers)

    # Standard CORS header for all other responses
    headers = {'Access-Control-Allow-Origin': '*'}

    try:
        # --- 2. Input Handling and Validation ---
        request_json = request.get_json(silent=True)
        
        if not request_json:
            return (jsonify({'error': 'No JSON data provided.'}), 400, headers)

        source_code = request_json.get('source_code')
        target_language = request_json.get('target_language')

        if not source_code or not target_language:
            return (jsonify({'error': 'Missing "source_code" or "target_language" in request.'}), 400, headers)

        # --- 3. Gemini Prompt Construction ---
        prompt = (
            f"Translate the following code into {target_language}. "
            "Only return the translated code and nothing else, "
            f"and make sure to include the proper code block formatting for {target_language}. "
            "Here is the code:\n\n"            f"{source_code}"
        )

        # --- 4. Gemini API Call ---
        # Using a model optimized for coding tasks
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )

        # --- 5. Return Response ---
        # The response text contains the markdown code block
        return (jsonify({'translated_code': response.text}), 200, headers)

    except Exception as e:
        print(f"An error occurred: {e}")
        return (jsonify({'error': f'An internal server error occurred: {e}'}), 500, headers)
