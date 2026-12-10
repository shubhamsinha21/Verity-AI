## BASIC RAG
-> query -> embedding model -> (vector embeddings generated)
-> (goes to knowledge base) -> Vector DB -> (performs simple similarity search operation, we call it retrieve and the contexts is called retrieved contexts) -> Retrieved contexts -> LLM -> (our llm will have both retrieved contexts and user query) -> Response

## BASIC RAG ARCHITECTURE:
1. we take documents
2. we extract the contents
3. we perform chunking
4. we take embedding model
5. we generate vector embeddings
6. this embeddings is stored to vector db
7. it performs similarity search operation
8. we get contexts
9. we give contexts and query to llm
10. we get response

## Problems With Simple RAG:
1. RAG retrieves even when retrieval is unnecessary
2. RAG blindly trusts retrieved documents
3. RAG doesn't verify its own answers

** lets take an example **
- Image added -> problem-simple-rag.png
![Simple RAG](images/problem-simple-rag.png)

## SELF RAG 
- stands for Self reflective RAG where the LLM actively judges its own retrieval, evidence and answers instead of blindly trusting retrieved documents.

- Steps involved
1. Should retrieval happen?
2. Are the retrieval documents relevant?
3. Is the generated response grounded in the retrieval documents?
4. Does the response actually answers the user's question?

** lets take an example **
- Image added -> problem-simple-rag.png
![SELF RAG](images/self-rag.png)

- here we have a self judge llm to take decisions.

## SELF-RAG ARCHITECTURE

- Generated contexts has 3 types:
1. Fully supported
2. Partially supported
3. No supported answers

![SELF RAG Architecture](images/self-rag-architecture.png)

- There should never be infinite loops, rather a max-iteration

## Implementation

Step-1:

- we are using FAISS as vector db for demonstration purpose.
- for production, we will use pinecone, etc



