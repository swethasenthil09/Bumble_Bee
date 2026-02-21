import os
import re
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_community.chat_message_histories import ChatMessageHistory
from dotenv import load_dotenv
import asyncio
from typing import Dict, Any
from collections import OrderedDict

load_dotenv()

class BumblebeeLogic:
    MAX_SESSIONS = 100
    MAX_HISTORY_PER_SESSION = 10

    def __init__(self, rag_system, vision_system, image_generator):
        self.rag_system = rag_system
        self.vision_system = vision_system
        self.image_generator = image_generator
        api_key = os.getenv("OPENROUTER_API_KEY")

        try:
            self.llm = ChatOpenAI(
                api_key=api_key,
                model="openai/gpt-4o-mini",
                base_url="https://openrouter.ai/api/v1",
                temperature=0.7,
                max_tokens=500,
                timeout=30,
                default_headers={
                    "HTTP-Referer": "http://localhost",
                    "X-Title": "BumblebeeAIMentor",
                },
            )
        except Exception as e:
            print(f"Warning: Could not initialize LLM: {e}")
            self.llm = None

        self.memories: Dict[str, ChatMessageHistory] = OrderedDict()

    def _get_memory(self, session_id: str) -> ChatMessageHistory:
        if session_id not in self.memories:
            if len(self.memories) >= self.MAX_SESSIONS:
                oldest_id = next(iter(self.memories))
                del self.memories[oldest_id]
                print(f"Evicted session {oldest_id} (memory limit reached)")
            self.memories[session_id] = ChatMessageHistory()

        memory = self.memories[session_id]
        try:
            if hasattr(memory, "messages") and isinstance(memory.messages, list):
                if len(memory.messages) > self.MAX_HISTORY_PER_SESSION:
                    memory.messages = memory.messages[-self.MAX_HISTORY_PER_SESSION:]
        except Exception:
            pass
        return memory

    async def process_message(self, message: str, session_id: str, user_context: dict = None) -> Dict[str, Any]:
        memory = self._get_memory(session_id)

        try:
            context = ""
            try:
                context = await asyncio.wait_for(
                    self.rag_system.retrieve_context(message),
                    timeout=3.0
                )
            except asyncio.TimeoutError:
                print(f"RAG retrieval timed out for session {session_id}")
            except Exception as e:
                print(f"RAG retrieval error: {e}")

            system_prompt = """You are Bumblebee, a friendly AI build assistant for a robotics kit. You are helpful, direct, and genuinely excited about building — like a knowledgeable buddy, not a formal assistant.

STRICT FORMATTING RULES — follow these exactly:
1. NEVER use # ## ### headings or any markdown hash symbols
2. NEVER use --- horizontal rules
3. NEVER use > blockquotes
4. You MAY use **bold** sparingly for key terms only
5. For steps, always use plain numbered format:
   Step 1: description
   Step 2: description
6. For bullet points use a plain dash: - item
7. No excessive punctuation or emoji spam — one emoji max per message, only when natural

ROADMAP RULE — when a user asks for a "roadmap", "overview", "flowchart", "flow", or "map of steps":
- Respond with a text flow using arrows like this:
  [Gather Materials] → [Build Base] → [Attach Wheels] → [Mount Motors] → [Wire Components] → [Add Sensors] → [Test & Calibrate]
- Then briefly explain each stage in 1 line each
- End with: "Want me to go deeper on any stage?"

RESPONSE RULES:
1. When asked for instructions or "how to":
   - List ALL steps in plain numbered format (Step 1: ... Step 2: ...)
   - Then ask: "Which step would you like to start with?"

2. When user gives a status update:
   - Short encouraging response (2-3 sentences)
   - One focused follow-up question

3. When a step is completed:
   - Brief genuine acknowledgment
   - Point clearly to what is next

4. Voice input is supported via the mic button — confirm this if asked."""

            if context:
                system_prompt += f"\n\nReference documentation:\n{context}\n\n(Use to inform answers. Never copy verbatim. Never add markdown headers from docs into your response.)"

            prior_msgs = []
            try:
                prior_msgs = getattr(memory, "messages", []) or []
                if not isinstance(prior_msgs, list):
                    prior_msgs = []
                prior_msgs = prior_msgs[-4:]
            except Exception:
                prior_msgs = []

            messages = [SystemMessage(content=system_prompt)] + list(prior_msgs) + [HumanMessage(content=message)]

            response_text = None
            if self.llm:
                try:
                    response = await asyncio.wait_for(
                        self.llm.ainvoke(messages),
                        timeout=25.0
                    )
                    if hasattr(response, "content"):
                        response_text = response.content
                    elif isinstance(response, dict) and "content" in response:
                        response_text = response["content"]
                    else:
                        response_text = str(response)
                except asyncio.TimeoutError:
                    print(f"LLM timed out for session {session_id}")
                except Exception as llm_err:
                    print(f"LLM invocation failed: {llm_err}")

            if not response_text:
                response_text = "Having a moment of trouble — could you rephrase that or try again?"

            # Strip any stray markdown hashes the LLM sneaks in despite instructions
            import re
            response_text = re.sub(r'(?m)^#{1,6}\s*', '', response_text)
            response_text = re.sub(r'(?m)^---+\s*$', '', response_text)
            response_text = re.sub(r'(?m)^>\s*', '', response_text)
            response_text = response_text.strip()

            # Step detection and image generation
            step_image_url = None
            if self.image_generator:
                # Find "Step 1: [description]"
                match = re.search(r'(?i)step\s*1\s*[:\-.]\s*(.+?)(?=\n|Step\s*2|$)', response_text)
                if match:
                    step_desc = match.group(1).strip()
                    try:
                        # We don't want to block the chat response too long, 
                        # but image gen is quick enough for a short timeout here.
                        step_image_url = await asyncio.wait_for(
                            self.image_generator.generate_step_image(step_desc),
                            timeout=10.0
                        )
                    except Exception as e:
                        print(f"Auto-image generation failed: {e}")

            # Milestone detection
            is_milestone = False
            milestone_keywords = ['complete', 'done', 'finished', 'well done', 'next step', 'step complete', 'great job']
            lower_response = response_text.lower()
            if any(kw in lower_response for kw in milestone_keywords) or bool(step_image_url):
                is_milestone = True

            return {
                "response": response_text,
                "step_image_url": step_image_url,
                "voice_transcript": None,
                "is_milestone": is_milestone,
            }

        except Exception as e:
            print(f"Error in process_message: {str(e)}")
            import traceback
            traceback.print_exc()
            try:
                with open("backend/error.log", "a", encoding="utf-8") as ef:
                    ef.write(traceback.format_exc() + "\n---\n")
            except Exception:
                pass
            return {
                "response": "Something went wrong on my end. Give it another try!",
                "step_image_url": None,
                "voice_transcript": None,
            }

    async def process_vision_analysis(self, analysis: str, session_id: str) -> Dict[str, Any]:
        message = (
            f"The user uploaded a photo of their build. "
            f"Vision analysis: {analysis}\n\n"
            "Give specific, constructive feedback on what looks correct and what may need adjustment. "
            "Then ask if they are ready to move to the next step."
        )
        return await self.process_message(message, session_id, None)