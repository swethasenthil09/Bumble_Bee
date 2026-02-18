from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
import base64

class VisionSystem:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro-latest")

    async def analyze_image(self, image_content: bytes, session_id: str) -> str:
        # Encode image to base64
        image_b64 = base64.b64encode(image_content).decode("utf-8")
        
        message = HumanMessage(
            content=[
                {
                    "type": "text",
                    "text": "Compare this image of a robotics kit build to what a correct build should look like (based on general robotics knowledge if specific manual is missing). Check for loose connections, flipped parts, or incorrect wiring. Describe what you see briefly."
                },
                {
                    "type": "image_url",
                    "image_url": f"data:image/jpeg;base64,{image_b64}" 
                }
            ]
        )
        
        response = self.llm.invoke([message])
        return response.content
