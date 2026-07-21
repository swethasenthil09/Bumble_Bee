🐝 𝐁𝐔𝐌𝐁𝐋𝐄𝐁𝐄𝐄 𝐀𝐈 𝐌𝐄𝐍𝐓𝐎𝐑

Bumblebee AI Mentor is an AI-powered mentoring assistant built to help users have meaningful conversations, find information from documents, and get insights from images. It combines an LLM, RAG-based document retrieval, conversation memory, and vision capabilities to provide useful and context-aware responses.

✨ 𝐊𝐄𝐘 𝐅𝐄𝐀𝐓𝐔𝐑𝐄𝐒

• 𝐀𝐈 𝐂𝐡𝐚𝐭 𝐌𝐞𝐧𝐭𝐨𝐫 – Have conversations with an AI mentor that can understand the context of previous messages.

• 𝐃𝐨𝐜𝐮𝐦𝐞𝐧𝐭-𝐁𝐚𝐬𝐞𝐝 𝐊𝐧𝐨𝐰𝐥𝐞𝐝𝐠𝐞 𝐑𝐞𝐭𝐫𝐢𝐞𝐯𝐚𝐥 – Uses RAG to find relevant information from uploaded documents and PDFs.

• 𝐈𝐦𝐚𝐠𝐞 𝐀𝐧𝐚𝐥𝐲𝐬𝐢𝐬 – Uses vision-capable AI models to analyze and understand uploaded images.

• 𝐂𝐨𝐧𝐯𝐞𝐫𝐬𝐚𝐭𝐢𝐨𝐧 𝐌𝐞𝐦𝐨𝐫𝐲 – Keeps track of recent messages so follow-up questions can be answered with better context.

• 𝐌𝐞𝐦𝐨𝐫𝐲 𝐌𝐚𝐧𝐚𝐠𝐞𝐦𝐞𝐧𝐭 – Limits the number of active sessions and stored messages to prevent memory usage from growing indefinitely.

• 𝐄𝐫𝐫𝐨𝐫 𝐇𝐚𝐧𝐝𝐥𝐢𝐧𝐠 & 𝐅𝐚𝐥𝐥𝐛𝐚𝐜𝐤𝐬 – Handles API failures and other errors gracefully instead of leaving users without a response.

• 𝐑𝐞𝐪𝐮𝐞𝐬𝐭 𝐓𝐢𝐦𝐞𝐨𝐮𝐭𝐬 – Uses time limits for external API calls to keep the application responsive.

• 𝐎𝐩𝐭𝐢𝐦𝐢𝐳𝐞𝐝 𝐄𝐦𝐛𝐞𝐝𝐝𝐢𝐧𝐠𝐬 – Uses deterministic 96-dimensional embeddings for document retrieval.

• 𝐁𝐚𝐜𝐤𝐠𝐫𝐨𝐮𝐧𝐝 𝐑𝐀𝐆 𝐋𝐨𝐚𝐝𝐢𝐧𝐠 – Loads documents in the background so the server can start without waiting for the entire RAG system to initialize.

🛠️ 𝐓𝐄𝐂𝐇 𝐒𝐓𝐀𝐂𝐊

• 𝐁𝐚𝐜𝐤𝐞𝐧𝐝: Python, FastAPI

• 𝐒𝐞𝐫𝐯𝐞𝐫: Uvicorn

• 𝐀𝐈 / 𝐋𝐋𝐌: OpenRouter API

• 𝐑𝐀𝐆: Document and PDF-based retrieval

• 𝐕𝐢𝐬𝐢𝐨𝐧: Vision-capable AI models

• 𝐄𝐦𝐛𝐞𝐝𝐝𝐢𝐧𝐠𝐬: Custom hash-based 96-dimensional embeddings

• 𝐓𝐞𝐬𝐭𝐢𝐧𝐠: Unit Tests and Integration Tests

🔄 𝐇𝐎𝐖 𝐈𝐓 𝐖𝐎𝐑𝐊𝐒

User Request
      ↓
FastAPI Backend
      ↓
Session & Conversation Memory
      ↓
 ┌───────────────┬───────────────┐
 │               │               │
 LLM Response   RAG Retrieval   Vision Analysis
 │               │               │
 └───────────────┴───────────────┘
                ↓
        Contextual Response

Depending on the user's request, Bumblebee can generate a response using the LLM, retrieve relevant information from documents, or analyze an uploaded image.

⚡ 𝐏𝐄𝐑𝐅𝐎𝐑𝐌𝐀𝐍𝐂𝐄 & 𝐎𝐏𝐓𝐈𝐌𝐈𝐙𝐀𝐓𝐈𝐎𝐍

The application has been optimized to improve response times, reliability, and memory usage.

• 𝐒𝐞𝐫𝐯𝐞𝐫 𝐬𝐭𝐚𝐫𝐭𝐮𝐩: Less than 1 second

• 𝐂𝐡𝐚𝐭 𝐫𝐞𝐪𝐮𝐞𝐬𝐭𝐬: Approximately 0.27–1.54 seconds

• 𝐅𝐨𝐥𝐥𝐨𝐰-𝐮𝐩 𝐦𝐞𝐬𝐬𝐚𝐠𝐞𝐬: Approximately 0.27–0.48 seconds

• 𝐕𝐢𝐬𝐢𝐨𝐧 𝐫𝐞𝐪𝐮𝐞𝐬𝐭𝐬: Approximately 1.15 seconds

• 𝐌𝐚𝐱𝐢𝐦𝐮𝐦 𝐚𝐜𝐭𝐢𝐯𝐞 𝐬𝐞𝐬𝐬𝐢𝐨𝐧𝐬: 100

• 𝐌𝐚𝐱𝐢𝐦𝐮𝐦 𝐦𝐞𝐬𝐬𝐚𝐠𝐞𝐬 𝐩𝐞𝐫 𝐬𝐞𝐬𝐬𝐢𝐨𝐧: 10

• 𝐌𝐚𝐱𝐢𝐦𝐮𝐦 𝐫𝐞𝐪𝐮𝐞𝐬𝐭 𝐭𝐢𝐦𝐞𝐨𝐮𝐭: 15 seconds

⚙️ 𝐊𝐄𝐘 𝐎𝐏𝐓𝐈𝐌𝐈𝐙𝐀𝐓𝐈𝐎𝐍𝐒

• Added LRU-based session eviction to prevent unlimited memory growth.

• Moved RAG document loading to background processing.

• Added timeouts for LLM, RAG, and vision API calls.

• Improved embedding generation for better and more consistent retrieval.

• Added graceful fallbacks when external AI services are unavailable.

• Improved error logging and overall error handling.

• Added type hints and better async processing throughout the application.

🧪 𝐓𝐄𝐒𝐓𝐈𝐍𝐆

The project includes unit tests and integration tests to verify the main features and ensure the application behaves correctly.

𝐔𝐍𝐈𝐓 𝐓𝐄𝐒𝐓𝐒

The unit test suite covers:

• Embedding generation and normalization

• Embedding dimensional correctness

• Text splitting and chunk overlap

• Empty input handling

• RAG initialization and document retrieval

• Vision system initialization

• Vision fallback handling

• Session memory limits

• LRU session eviction

• Message processing and fallback responses

𝐈𝐍𝐓𝐄𝐆𝐑𝐀𝐓𝐈𝐎𝐍 𝐓𝐄𝐒𝐓𝐒

The integration tests cover:

• GET / – Backend health check

• POST /chat – AI chat and session-based conversations

• POST /upload-vision – Image analysis

• Invalid requests and file handling

• Validation and error responses

All implemented unit and integration tests are currently passing.

🚀 𝐆𝐄𝐓𝐓𝐈𝐍𝐆 𝐒𝐓𝐀𝐑𝐓𝐄𝐃

𝟏. 𝐂𝐋𝐎𝐍𝐄 𝐓𝐇𝐄 𝐑𝐄𝐏𝐎𝐒𝐈𝐓𝐎𝐑𝐘

git clone <your-repository-url>
cd <your-project-folder>

𝟐. 𝐒𝐄𝐓 𝐔𝐏 𝐄𝐍𝐕𝐈𝐑𝐎𝐍𝐌𝐄𝐍𝐓 𝐕𝐀𝐑𝐈𝐀𝐁𝐋𝐄𝐒

Create a .env file using the provided example:

cp .env.example .env

Add your configuration:

OPENROUTER_API_KEY=your_api_key_here
SERVER_HOST=0.0.0.0
SERVER_PORT=8000

The OPENROUTER_API_KEY is needed for the LLM and vision features. Without the key, the application can still handle requests using its available fallback mechanisms.

𝟑. 𝐒𝐓𝐀𝐑𝐓 𝐓𝐇𝐄 𝐁𝐀𝐂𝐊𝐄𝐍𝐃

Run the FastAPI server using:

python -m uvicorn backend.main:app --reload

The backend will be available at:

http://localhost:8000

🧪 𝐑𝐔𝐍𝐍𝐈𝐍𝐆 𝐓𝐄𝐒𝐓𝐒

𝐑𝐮𝐧 𝐔𝐧𝐢𝐭 𝐓𝐞𝐬𝐭𝐬:

python unit_tests.py

𝐑𝐮𝐧 𝐈𝐧𝐭𝐞𝐠𝐫𝐚𝐭𝐢𝐨𝐧 𝐓𝐞𝐬𝐭𝐬:

Start the backend first, then run:

python integration_test.py

𝐐𝐮𝐢𝐜𝐤 𝐌𝐚𝐧𝐮𝐚𝐥 𝐓𝐞𝐬𝐭:

python test_request.py

📡 𝐀𝐏𝐈 𝐄𝐍𝐃𝐏𝐎𝐈𝐍𝐓𝐒

𝐇𝐞𝐚𝐥𝐭𝐡 𝐂𝐡𝐞𝐜𝐤

GET /

Checks whether the backend is running.

𝐂𝐡𝐚𝐭

POST /chat

Sends a message to the AI mentor and returns a response while maintaining the user's session context.

𝐕𝐢𝐬𝐢𝐨𝐧 𝐀𝐧𝐚𝐥𝐲𝐬𝐢𝐬

POST /upload-vision

Accepts an uploaded image and uses a vision-capable AI model to analyze it.

🔒 𝐅𝐔𝐓𝐔𝐑𝐄 𝐈𝐌𝐏𝐑𝐎𝐕𝐄𝐌𝐄𝐍𝐓𝐒

The current system works well for development and deployment, but the following improvements can be considered when scaling the application:

• Move session storage from memory to Redis or PostgreSQL.

• Use a secure secrets manager such as AWS Secrets Manager or HashiCorp Vault for API keys.

• Add Nginx or another reverse proxy for multi-worker deployments.

• Add application monitoring using Prometheus.

• Introduce centralized logging using an ELK stack.

• Add semantic caching to improve response times for repeated RAG queries.

📌 𝐏𝐑𝐎𝐉𝐄𝐂𝐓 𝐒𝐓𝐀𝐓𝐔𝐒

The application has been tested and optimized for deployment with the current architecture.

✓ Unit tests implemented and passing

✓ Integration tests implemented and passing

✓ Memory limits and LRU eviction added

✓ API timeouts implemented

✓ Error handling and fallback responses added

✓ Performance optimizations completed

✓ Type hints added

✓ Async processing improved

✓ Environment configuration documented

✓ RAG document retrieval implemented

✓ Vision analysis implemented

🐝 𝐁𝐮𝐦𝐛𝐥𝐞𝐛𝐞𝐞 𝐀𝐈 𝐌𝐞𝐧𝐭𝐨𝐫

An AI-powered mentor that brings together conversation, document knowledge, and vision-based assistance in one place.
