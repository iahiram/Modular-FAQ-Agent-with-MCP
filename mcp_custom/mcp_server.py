import os
import asyncio
from mcp.server.fastmcp import FastMCP
from langchain_ollama import OllamaEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from configurations.app_setting import OLLAMA_URL, QDRANT_URL, COLLECTION_NAME

# 1. Initialize FastMCP
mcp = FastMCP("FAQ Server")

# 2. Setup Qdrant and Embeddings
embeddings = OllamaEmbeddings(
    model="nomic-embed-text",
    base_url=OLLAMA_URL
)

client = QdrantClient(url=QDRANT_URL)
vector_store = QdrantVectorStore(
    client=client,
    collection_name=COLLECTION_NAME,
    embedding=embeddings,
)

@mcp.tool()
async def search_faq_tool(query: str) -> str:
    """Search for information about company policies and FAQs using similarity search."""
    try:
        # Perform similarity search with score
        results = vector_store.similarity_search_with_score(query, k=2)
        
        if not results:
            return "I couldn't find specific information on that topic in our FAQ. Please contact HR."
        
        formatted_results = []
        for doc, score in results:
            formatted_results.append(f"[Score: {score:.4f}] {doc.page_content}")
            
        return "\n".join(formatted_results)
    except Exception as e:
        return f"Error searching FAQ: {str(e)}"

if __name__ == "__main__":
    mcp.run(transport='stdio')
