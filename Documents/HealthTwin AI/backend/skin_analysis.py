import os
import base64
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
)


def analyze_skin(image_path):

    mime_type = "image/png" if image_path.lower().endswith(".png") else "image/jpeg"

    with open(image_path, "rb") as image:
        base64_image = base64.b64encode(image.read()).decode("utf-8")

    completion = client.chat.completions.create(
        model="openai/gpt-4o",
        max_tokens=500,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": """
You are HealthTwin AI, a cosmetic skin care assistant.

Describe only visible cosmetic skin features in the image.
Do not diagnose medical conditions or diseases.

Provide general skincare observations and non-medical
skincare suggestions.

Use this format:

Skin Score: __/100

Acne:
Pigmentation:
Dark Circles:
Oiliness:
Hydration:

Recommendations:
1.
2.
3.
4.
"""
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{base64_image}"
                        }
                    }
                ]
            }
        ]
    )

    return completion.choices[0].message.content
