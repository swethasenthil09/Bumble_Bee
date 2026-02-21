import os
import glob
import asyncio
import hashlib
from typing import List


class SimpleDoc:
    def __init__(self, text: str, meta: dict = None):
        self.page_content = text
        self.metadata = meta or {}


class SimpleRetriever:
    def __init__(self, docs: List[SimpleDoc], vectors: List[List[float]], k: int = 3):
        self.docs = docs
        self.vectors = vectors
        self.k = k

    async def ainvoke(self, query: str) -> List[SimpleDoc]:
        qv = _simple_embed(query)
        # compute cosine similarity
        sims = []
        for v in self.vectors:
            sims.append(_cosine_similarity(qv, v))
        # get top k
        idxs = sorted(range(len(sims)), key=lambda i: sims[i], reverse=True)[: self.k]
        return [self.docs[i] for i in idxs]


def _simple_embed(text: str, dim: int = 96) -> List[float]:
    """Fast deterministic embedding with improved quality."""
    if not text:
        return [0.0] * dim
    
    # Use multiple hash passes for better distribution
    h1 = hashlib.sha256(text.encode("utf-8")).digest()
    h2 = hashlib.md5(text.encode("utf-8")).digest()
    
    vals = []
    for i in range(dim):
        # Mix both hashes for better distribution
        byte_idx = i % len(h1)
        h1_val = h1[byte_idx] / 255.0
        h2_val = h2[i % len(h2)] / 255.0
        # Average and add slight variation
        vals.append((h1_val + h2_val) / 2.0 * (0.9 + 0.2 * (i % 5) / 5.0))
    
    # normalize
    norm = sum(x * x for x in vals) ** 0.5 or 1.0
    return [x / norm for x in vals]


def _cosine_similarity(a: List[float], b: List[float]) -> float:
    # assume equal length
    dot = sum(x * y for x, y in zip(a, b))
    na = sum(x * x for x in a) ** 0.5 or 1.0
    nb = sum(y * y for y in b) ** 0.5 or 1.0
    return dot / (na * nb)


def _split_text(text: str, chunk_size: int = 1000, overlap: int = 100):
    if not text:
        return []
    chunks = []
    start = 0
    text_len = len(text)
    while start < text_len:
        end = min(start + chunk_size, text_len)
        chunks.append(text[start:end])
        start = max(end - overlap, end)
    return chunks


class RAGSystem:
    def __init__(self):
        self.data_dir = "data"
        self.persist_directory = "chroma_db"
        self.retriever = None
        self._initialized = False

    async def initialize(self) -> None:
        """Initialize RAG system asynchronously without blocking."""
        if self._initialized:
            return
        
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir, exist_ok=True)

        # Run document loading in thread pool to avoid blocking startup
        await asyncio.get_event_loop().run_in_executor(
            None,
            self._load_documents
        )
        self._initialized = True
        print("RAG System fully initialized")

    def _load_documents(self) -> None:
        """Synchronous document loading (runs in executor thread)."""
        pdfs = glob.glob(os.path.join(self.data_dir, "*.pdf")) + glob.glob("*.pdf")
        pdfs = list(set(pdfs))
        documents = []

        if not pdfs:
            # create simple text file
            self._create_dummy_text()
            pdfs = []

        # Try to extract text from PDFs if present, otherwise look for .txt
        for p in pdfs:
            try:
                # Import dynamically so static analyzers don't require a specific PDF lib
                import importlib

                PdfReader = None
                # prefer pypdf (modern) then PyPDF2
                for mod_name, attr in (("pypdf", "PdfReader"), ("PyPDF2", "PdfReader")):
                    try:
                        pdfmod = importlib.import_module(mod_name)
                        PdfReader = getattr(pdfmod, attr, None)
                        if PdfReader:
                            break
                    except Exception:
                        PdfReader = None

                if PdfReader is None:
                    raise ImportError("No suitable PDF reader (pypdf or PyPDF2) installed")

                reader = PdfReader(p)
                text = []
                # pypdf uses .pages; PyPDF2 may expose pages similarly
                for page in getattr(reader, "pages", []):
                    extractor = getattr(page, "extract_text", None)
                    if callable(extractor):
                        text.append(extractor() or "")
                    else:
                        # fallback for older APIs
                        try:
                            text.append(page.extractText() or "")
                        except Exception:
                            text.append("")

                documents.append("\n\n".join(text))
                print(f"Loaded PDF {p} with {len(text)} pages")
            except Exception as e:
                print(f"Could not read PDF {p}: {e}")

        # Also include any .txt files
        for t in glob.glob(os.path.join(self.data_dir, "*.txt")) + glob.glob("*.txt"):
            try:
                with open(t, "r", encoding="utf-8") as f:
                    documents.append(f.read())
                    print(f"Loaded text file {t}")
            except Exception as e:
                print(f"Could not read text file {t}: {e}")

        if not documents:
            print("No documents to index; RAG will return empty context.")
            return

        chunks = []
        for doc in documents:
            for c in _split_text(doc, chunk_size=1000, overlap=100):
                chunks.append(c)

        docs = [SimpleDoc(text=c) for c in chunks]
        vectors = [_simple_embed(d.page_content) for d in docs]

        self.retriever = SimpleRetriever(docs, vectors, k=3)
        print("RAG System initialized with", len(docs), "chunks")

    def _create_dummy_text(self) -> None:
        p = os.path.join(self.data_dir, "robotdoc1.txt")
        try:
            with open(p, "w", encoding="utf-8") as f:
                f.write("Bumblebee Robotics Kit Manual\nStep 1: Attach the left wheel to the axle.\nStep 2: Connect the battery pack to the controller.\n")
            print(f"Created dummy text at {p}")
        except Exception as e:
            print(f"Failed to create dummy text: {e}")

    async def retrieve_context(self, query: str) -> str:
        """Retrieve context with fallback to empty string."""
        if not self.retriever:
            return ""
        try:
            docs = await self.retriever.ainvoke(query)
            return "\n\n".join([d.page_content for d in docs])
        except Exception as e:
            print(f"Error retrieving context: {e}")
            return ""


if __name__ == "__main__":
    import asyncio

    rag = RAGSystem()
    asyncio.run(rag.initialize())