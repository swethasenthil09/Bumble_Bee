import os
import httpx
import asyncio
from dotenv import load_dotenv

load_dotenv()

class ImageGenerator:
    """Generates step-by-step assembly diagrams using DALL-E via OpenRouter."""

    def __init__(self):
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        self.enabled = bool(self.api_key)
        if not self.enabled:
            print("Warning: ImageGenerator disabled — OPENROUTER_API_KEY not set")

    async def generate_step_image(self, step_description: str) -> str | None:
        """
        Generate a clean assembly diagram for a given step description.
        Returns a URL string or None if generation fails.
        """
        if not self.enabled:
            return None

        prompt = (
            f"Clean technical illustration for a robotics assembly step: {step_description}. "
            "Style: minimal flat design, white background, clear labels, "
            "like a professional instruction manual diagram. No text overlays."
        )

        try:
            async with httpx.AsyncClient(timeout=60) as client:
                # We use the chat/completions endpoint as it's the most widely supported on OpenRouter
                # for image generation now.
                response = await client.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "HTTP-Referer": "http://localhost",
                        "X-Title": "BumblebeeAIMentor",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": "openai/dall-e-3",
                        "messages": [
                            {
                                "role": "user",
                                "content": [
                                    {"type": "text", "text": prompt}
                                ]
                            }
                        ],
                        # Try without response_format or modalities first for maximum compatibility
                        # as some OpenRouter routes handle this via model choice.
                    }
                )

                if response.status_code == 200:
                    data = response.json()
                    choices = data.get("choices", [])
                    if not choices:
                        return None
                    
                    message = choices[0].get("message", {})
                    # 1. Check for image_url field in the choice
                    url = message.get("image_url")
                    
                    # 2. Check content list (common for multimodal models)
                    content = message.get("content")
                    if isinstance(content, list):
                        for item in content:
                            if item.get("type") == "image_url":
                                return item.get("image_url", {}).get("url")
                            if item.get("type") == "image":
                                return item.get("image", {}).get("url") or item.get("url")
                    
                    # 3. Check for base64 or other common fields
                    if not url and isinstance(content, str):
                        # Sometimes the URL is just in the text content
                        if "http" in content:
                            import re
                            urls = re.findall(r'https?://[^\s<>"]+|www\.[^\s<>"]+', content)
                            if urls: return urls[0]

                    if url:
                        print(f"Generated image for step: {step_description[:50]}...")
                        return url
                    
                    print(f"No image URL found in standard fields: {data}")
                    return None
                    
                else:
                    print(f"Image generation failed ({response.status_code}): {response.text}")
                    return None

        except Exception as e:
            print(f"Image generation error: {e}")
            return None


if __name__ == "__main__":
    import asyncio
    gen = ImageGenerator()
    url = asyncio.run(gen.generate_step_image("Attach the left wheel to the axle"))
    print("Generated URL:", url)
