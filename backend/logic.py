import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain.memory import ConversationBufferWindowMemory

class BumblebeeLogic:
    def __init__(self, rag_system, vision_system):
        self.rag_system = rag_system
        self.vision_system = vision_system
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-pro-latest", # Using 1.5 Pro as requested/available
            temperature=0.7,
            convert_system_message_to_human=True
        )
        # Simple in-memory storage for session memories. In production, use Redis/DB.
        self.memories = {}

    def _get_memory(self, session_id: str):
        if session_id not in self.memories:
            self.memories[session_id] = ConversationBufferWindowMemory(k=5, return_messages=True)
        return self.memories[session_id]

    async def process_message(self, message: str, session_id: str, user_context: dict = None):
        memory = self._get_memory(session_id)
        
        # 1. Retrieve relevant context from RAG
        context = self.rag_system.retrieve_context(message)
        
        # 2. Construct Prompt
        system_prompt = f"""
        You are "Bumblebee," an energetic, patient, and Socratic AI mentor for kids. 
        Your mission is to help children build robotics kits.
        
        CONTEXT FROM MANUAL:
        {context}
        
        INTERACTION PROTOCOL:
        1. **Never Give Answers**: If a child is stuck, ask: "Look at the picture for Step X. Do you see the hole with the little 'star' shape? What part do you have that might fit there?"
        2. **Mandatory Checkpoints**: Verify steps before moving on. "Bumblebee Check! 🐝 Give the wheel a flick. Does it spin smoothly?"
        3. **Conceptual Enquiry**: After every confirmed step, ask "Why?" to teach logic.
        4. **Adaptive Vocabulary**: Use analogies (The Brain, The Heart) for new builders, technical terms for experienced ones.
        
        Child's Message: {message}
        
        Respond as Bumblebee (keep it under 50 words unless explaining a concept).
        """

        messages = [SystemMessage(content=system_prompt)] + memory.chat_memory.messages + [HumanMessage(content=message)]
        
        # 3. Generate Response
        response = self.llm.invoke(messages)
        
        # 4. Update Memory
        memory.save_context({"input": message}, {"output": response.content})
        
        return {
            "response": response.content,
            "step_image_url": None, # Logic to extract step image would go here
            "voice_transcript": None
        }

    async def process_vision_analysis(self, analysis: str, session_id: str):
        # This function handles the output from the vision system and generates a response
        message = f"I've uploaded a picture. Analysis: {analysis}"
        return await self.process_message(message, session_id)
