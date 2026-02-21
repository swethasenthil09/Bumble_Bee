from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
import base64
import os
import asyncio
from PIL import Image
import io
from dotenv import load_dotenv

load_dotenv()

class VisionSystem:
    def __init__(self):
        api_key = os.getenv("OPENROUTER_API_KEY")
        try:
            self.llm = ChatOpenAI(
                api_key=api_key,
                model="openai/gpt-4o-mini",
                base_url="https://openrouter.ai/api/v1",
                timeout=30,  # Increased from 10 → 30s
                default_headers={
                    "HTTP-Referer": "http://localhost",  # Required by OpenRouter
                    "X-Title": "RoboticsAssistant",
                },
            )
            print("Vision LLM initialized successfully.")
        except Exception as e:
            print(f"Warning: Vision LLM init failed: {e}")
            self.llm = None

    def _get_mime_type(self, image_content: bytes) -> str:
        """Detect image MIME type from bytes using PIL (replaces deprecated imghdr)."""
        try:
            with Image.open(io.BytesIO(image_content)) as img:
                img_format = img.format.lower() if img.format else "jpeg"
                mime_map = {
                    "jpeg": "image/jpeg",
                    "jpg": "image/jpeg",
                    "png": "image/png",
                    "gif": "image/gif",
                    "webp": "image/webp",
                }
                return mime_map.get(img_format, "image/jpeg")
        except Exception as e:
            print(f"MIME detection failed: {e}")
            return "image/jpeg"  # Safe fallback

    async def analyze_image(self, image_content: bytes, session_id: str) -> str:
        """Analyze image using proper multimodal message format."""
        if not self.llm:
            return "Image uploaded. (LLM unavailable for detailed analysis)"

        try:
            image_b64 = base64.b64encode(image_content).decode("utf-8")
            mime_type = self._get_mime_type(image_content)

            # ✅ Correct multimodal format for GPT-4o-mini via OpenRouter
            message = HumanMessage(
                content=[
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{image_b64}",
                            "detail": "low",  # Use "low" for speed/cost, "high" for detail
                        },
                    },
                    {
                        "type": "text",
                        "text": (
                            "Analyze this robotics kit image and describe:\n"
                            "1. Any visible connections or wiring\n"
                            "2. Potential assembly issues (loose parts, flipped components)\n"
                            "3. Overall build quality assessment\n"
                            "Keep response to 2-3 sentences."
                        ),
                    },
                ]
            )

            response = await asyncio.wait_for(
                self.llm.ainvoke([message]),
                timeout=30.0,  # Matches the client-level timeout
            )
            return response.content

        except asyncio.TimeoutError:
            return "Image analysis timed out. The model took too long to respond — try a smaller image or retry."
        except Exception as e:
            print(f"Vision analysis error ({type(e).__name__}): {e}")
            return f"Image received but analysis failed ({type(e).__name__}). Check API key and model availability."