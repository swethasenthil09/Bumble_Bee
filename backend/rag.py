import os
import glob
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma # Updated import
from langchain.chains import RetrievalQA
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate

class RAGSystem:
    def __init__(self):
        self.vector_store = None
        self.retriever = None
        self.data_dir = "data"
        self.persist_directory = "chroma_db"
        
    async def initialize(self):
        """Initializes the RAG system: loads PDFs, embeds them, and sets up the retriever."""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            print(f"Created {self.data_dir} directory.")
            # Create dummy PDF if empty for testing
            if not glob.glob(f"{self.data_dir}/*.pdf"):
                self._create_dummy_pdf()

        pdf_files = glob.glob(f"{self.data_dir}/*.pdf")
        if not pdf_files:
            print("No PDF files found to index.")
            return

        documents = []
        for file_path in pdf_files:
            try:
                loader = PyPDFLoader(file_path)
                docs = loader.load()
                documents.extend(docs)
                print(f"Loaded {len(docs)} pages from {file_path}")
            except Exception as e:
                print(f"Error loading {file_path}: {e}")

        if not documents:
            return

        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        texts = text_splitter.split_documents(documents)

        # Retrieve API Key
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            print("WARNING: GOOGLE_API_KEY not found unless using Vertex AI. Embeddings might fail.")

        embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001") # or text-embedding-004

        try:
            self.vector_store = Chroma.from_documents(
                documents=texts, 
                embedding=embeddings,
                persist_directory=self.persist_directory
            )
            self.retriever = self.vector_store.as_retriever(search_kwargs={"k": 3})
            print("RAG System initialized and indexed.")
        except Exception as e:
            print(f"Failed to initialize ChromaDB: {e}")

    def _create_dummy_pdf(self):
        """Creates a dummy PDF for testing purposes."""
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, txt="Bumblebee Robotics Kit Manual", ln=1, align="C")
        pdf.cell(200, 10, txt="Step 1: Attach the left wheel to the axle.", ln=2, align="L")
        pdf.cell(200, 10, txt="Step 2: Connect the battery pack to the controller.", ln=2, align="L")
        pdf.output(f"{self.data_dir}/robotdoc1.pdf")
        print(f"Created dummy PDF at {self.data_dir}/robotdoc1.pdf")

    def retrieve_context(self, query: str) -> str:
        if not self.retriever:
            return ""
        
        docs = self.retriever.get_relevant_documents(query)
        return "\n\n".join([doc.page_content for doc in docs])
