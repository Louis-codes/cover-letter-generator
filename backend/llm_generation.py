from openai import OpenAI
from google import genai
import dotenv
import os

dotenv.load_dotenv()


def generate_content(llm_provider, system_prompt, user_prompt):
    llm = llm_provider.lower().strip()

    if llm == "openai":
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        response = client.chat.completions.create(
            model='gpt-4o',
            messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt},
            ])
        return response.choices[0].message.content

    elif llm == "gemini":
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            config={"system_instruction": system_prompt},
            contents=user_prompt)
        return response.text

    raise ValueError(f"Unsupported LLM provider: '{llm_provider}'. Choose 'openai' or 'gemini'.")
