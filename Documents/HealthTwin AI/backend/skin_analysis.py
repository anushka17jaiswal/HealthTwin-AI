
import os
import base64
import mimetypes
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise ValueError("OPENROUTER_API_KEY is missing")

client = OpenAI(
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1",
)


def analyze_skin(image_path):

    if not os.path.exists(image_path):
        raise FileNotFoundError("Skin image not found")

    mime_type, _ = mimetypes.guess_type(image_path)

    if mime_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise ValueError("Only JPG, PNG and WEBP images are supported")

    with open(image_path, "rb") as image:
        base64_image = base64.b64encode(image.read()).decode("utf-8")

    prompt = """
You are HealthTwin AI, a friendly cosmetic skincare assistant.

Analyze only visible, non-medical cosmetic characteristics
of the uploaded skin image.

You are allowed to describe:
- Clearly visible pimples or acne-like spots
- Visible pigmentation or dark spots
- Visible redness
- Visible under-eye darkness
- General appearance of skin texture

Important rules:
- Do not identify the person.
- Do not infer age, ethnicity, identity or other personal traits.
- Do not diagnose diseases or medical conditions.
- Do not claim to detect oiliness or hydration unless clearly
  observable. Say "Cannot determine from image" when uncertain.
- Do not invent observations.
- Give gentle, general skincare suggestions.
- If the image is unclear, ask for a clearer image.

Return your response in this format:

SKIN OBSERVATION:
ACNE / VISIBLE SPOTS:
PIGMENTATION:
UNDER-EYE APPEARANCE:
REDNESS:
SKIN TEXTURE:

GENERAL SKINCARE RECOMMENDATIONS:
1.
2.
3.
4.

DISCLAIMER:
This is a general cosmetic observation, not a medical diagnosis.
"""

    completion = client.chat.completions.create(
        model="google/gemini-3-flash-preview",
        max_tokens=700,
        temperature=0.3,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{base64_image}",
                            "detail": "high"
                        }
                    }
                ]
            }
        ]
    )

    result = completion.choices[0].message.content

    if not result:
        raise ValueError("AI returned an empty response")

    return result
