from langchain_ollama import OllamaEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams
from langchain_core.documents import Document

# 1. Configuration
COLLECTION_NAME = "company_faqs"
OLLAMA_URL = "http://localhost:11434"
QDRANT_URL = "http://localhost:6333"

# 2. Initialize Embeddings
embeddings = OllamaEmbeddings(
    model="nomic-embed-text",
    base_url=OLLAMA_URL
)

# 3. Sample FAQ Data
faq_data = [
    {"question": "What are the company benefits?", "answer": "We offer health insurance, 401k matching, and flexible PTO."},
    {"question": "What is the remote work policy?", "answer": "We follow a hybrid model: 3 days office, 2 days remote."},
    {"question": "Where is the main office located?", "answer": "The main office is in San Francisco, CA."},
    {"question": "How can I contact support?", "answer": "You can reach us at support@example.com."},
    {"question": "What are the recruitment roles?", "answer": "We are currently hiring for Software Engineer and Product Manager roles."}
]

# Convert to LangChain Documents
documents = [
    Document(page_content=item["answer"], metadata={"question": item["question"]})
    for item in faq_data
]

def ingest():
    print("🚀 Connecting to Qdrant...")
    client = QdrantClient(url=QDRANT_URL)
    
    # Check if collection exists, if not create it
    collections = client.get_collections().collections
    exists = any(c.name == COLLECTION_NAME for c in collections)
    
    if not exists:
        print(f"Creating collection: {COLLECTION_NAME}")
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=768, distance=Distance.COSINE),
        )
    
    print("📥 Ingesting FAQs into Qdrant...")
    vector_store = QdrantVectorStore(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding=embeddings,
    )
    
    vector_store.add_documents(documents)
    print("✅ Ingestion complete!")

if __name__ == "__main__":
    ingest()
