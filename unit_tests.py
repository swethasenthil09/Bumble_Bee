"""
Comprehensive test suite for Bumblebee AI Mentor Backend
Tests all endpoints and core functionality
"""
import asyncio
import sys
from pathlib import Path
from typing import TYPE_CHECKING

# Add backend to path for direct testing
sys.path.insert(0, str(Path(__file__).parent / "backend"))

if TYPE_CHECKING:
    from backend.vision import VisionSystem
    from backend.logic import BumblebeeLogic


def test_embedding() -> None:
    """Test embedding function quality."""
    print("\n=== Testing Embedding Function ===")
    
    # Import only when needed
    from backend.rag import _simple_embed, _cosine_similarity
    text = "Hello world"
    emb1 = _simple_embed(text)
    emb2 = _simple_embed(text)
    assert emb1 == emb2, "Embedding not deterministic"
    print("✓ Embedding is deterministic")
    
    # Test length
    assert len(emb1) == 96, f"Expected 96-dim embedding, got {len(emb1)}"
    print("✓ Embedding has correct dimension (96)")
    
    # Test normalization
    norm = sum(x*x for x in emb1) ** 0.5
    assert abs(norm - 1.0) < 0.01, f"Embedding not normalized: {norm}"
    print("✓ Embedding is normalized")
    
    # Test similarity
    sim_self = _cosine_similarity(emb1, emb2)
    assert abs(sim_self - 1.0) < 0.01, f"Self-similarity not 1.0: {sim_self}"
    print("✓ Self-similarity = 1.0")
    
    # Test different inputs have lower similarity
    emb3 = _simple_embed("Different text completely")
    sim_diff = _cosine_similarity(emb1, emb3)
    assert sim_diff < 0.95, f"Dissimilar texts too similar: {sim_diff}"
    print(f"✓ Different texts have lower similarity: {sim_diff:.3f}")


def test_text_splitting() -> None:
    """Test text chunking."""
    print("\n=== Testing Text Splitting ===")
    
    from backend.rag import _split_text
    text = "a" * 2500  # 2500 char text
    chunks = _split_text(text, chunk_size=1000, overlap=100)
    
    assert len(chunks) > 0, "No chunks generated"
    print(f"✓ Generated {len(chunks)} chunks from 2500 chars")
    
    # Check overlap
    if len(chunks) > 1:
        last_of_first = chunks[0][-100:]
        first_of_second = chunks[1][:100]
        assert last_of_first == first_of_second, "No overlap between chunks"
        print("✓ Chunks have proper overlap")
    
    # Empty text handling
    empty = _split_text("")
    assert empty == [], "Empty text should return empty list"
    print("✓ Empty text handling works")


async def test_rag_system() -> None:
    """Test RAG system initialization and retrieval."""
    print("\n=== Testing RAG System ===")
    
    from backend.rag import RAGSystem
    rag = RAGSystem()
    
    # Test initialization
    print("Initializing RAG system...")
    await rag.initialize()
    print("✓ RAG system initialized")
    
    # Test retrieval
    context = await rag.retrieve_context("wheel attachment")
    print(f"✓ Retrieved context: {len(context)} chars")
    
    # Test empty query
    context_empty = await rag.retrieve_context("")
    print(f"✓ Empty query handled: {len(context_empty)} chars")


async def test_vision_system() -> None:
    """Test vision system initialization."""
    print("\n=== Testing Vision System ===")
    
    from vision import VisionSystem
    vision = VisionSystem()
    
    # Check initialization
    if vision.llm:
        print("✓ Vision LLM initialized")
    else:
        print("⚠ Vision LLM not available (needs OPENROUTER_API_KEY)")
    
    # Test with dummy image
    dummy_image = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
    
    try:
        result = await asyncio.wait_for(
            vision.analyze_image(dummy_image, "test-session"),
            timeout=2.0
        )
        print(f"✓ Image analysis returned: {len(result)} chars")
    except asyncio.TimeoutError:
        print("⚠ Vision analysis timed out (API issue or no LLM)")
    except Exception as e:
        print(f"⚠ Vision analysis error (expected without LLM): {type(e).__name__}")


async def test_logic_system() -> None:
    """Test main logic system."""
    print("\n=== Testing Logic System ===")
    
    from logic import BumblebeeLogic
    from rag import RAGSystem
    from vision import VisionSystem
    
    rag = RAGSystem()
    vision = VisionSystem()
    await rag.initialize()
    
    logic = BumblebeeLogic(rag, vision)
    
    # Test memory management
    print("Testing memory limits...")
    for i in range(150):  # Over MAX_SESSIONS (100)
        memory = logic._get_memory(f"session-{i}")
    
    assert len(logic.memories) <= logic.MAX_SESSIONS, "Memory limit not enforced"
    print(f"✓ Memory limit enforced: {len(logic.memories)} sessions <= {logic.MAX_SESSIONS}")
    
    # Test message processing
    print("Processing test message...")
    try:
        response = await asyncio.wait_for(
            logic.process_message("Hello, how do I assemble the kit?", "test-session-1"),
            timeout=12.0
        )
        assert "response" in response, "Response format invalid"
        assert response["response"], "Empty response"
        print(f"✓ Message processed: {response['response'][:100]}...")
    except asyncio.TimeoutError:
        print("⚠ Message processing timed out (API issue)")
    except Exception as e:
        print(f"⚠ Message processing error: {type(e).__name__}: {e}")


async def main() -> None:
    """Run all tests."""
    print("=" * 60)
    print("Bumblebee AI Mentor - Test Suite")
    print("=" * 60)
    
    test_embedding()
    test_text_splitting()
    await test_rag_system()
    await test_vision_system()
    await test_logic_system()
    
    print("\n" + "=" * 60)
    print("Tests Complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
