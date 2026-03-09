import ollama
from openai import OpenAI
from concurrent.futures import ThreadPoolExecutor

from settings import *

def call_ollama(user_message: str) -> str:
    """
    Use ollama to generate text
        :param user_message: user_message
        :return: Generated text
    """
    try:
        response = ollama.chat(model=OLLAMA_MODEL_NAME, messages=[
            {'role': 'system', 'content': 'You are a helpful assistant.'},
            {'role': 'user', 'content': user_message},
        ])
        
        ai_response = response['message']['content']
        return ai_response
        
    except Exception as e:
        print(f"Error: {e}")
        return None
    

def call_api(user_message) -> str:
    """
    Use openai llm to generate text
        :param user_message: user_message
        :return: Generated text
    """
    try:
        client = OpenAI(
            api_key=API_KEY,
            base_url=BASE_URL,
        )

        completion = client.chat.completions.create(
            model=MODEL_NAME,  
            messages=[
                {'role': 'system', 'content': 'You are a helpful assistant.'},
                {'role': 'user', 'content': user_message}
            ]
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"Error:{e}"

def batch_call_api(message_batch) -> list:    
    with ThreadPoolExecutor(max_workers=10) as executor:
        results = executor.map(call_api, message_batch)

    return list(results)
