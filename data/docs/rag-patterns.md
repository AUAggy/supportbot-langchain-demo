---
source_url: "https://python.langchain.com/docs/tutorials/rag/"
topic: "RAG patterns"
---

# RAG Patterns

Retrieval-augmented generation, or RAG, grounds model responses in external documents. Instead of asking the model to answer only from prior training, the application retrieves relevant context and gives that context to the model.

A basic RAG pipeline has six steps:

1. Load documents.
2. Split documents into chunks.
3. Embed chunks as vectors.
4. Store vectors in a vector store.
5. Retrieve relevant chunks for a query.
6. Generate an answer using the retrieved context.

In SupportBot, markdown files are loaded from `data/docs/`, split into chunks, embedded with a local Hugging Face model, stored in FAISS, and retrieved through the `search_docs` tool.

RAG is most valuable when the relevant information is private, new, version-specific, or too detailed to trust model memory.
