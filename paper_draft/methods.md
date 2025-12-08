# Methods

This study follows the Design Science Research Methodology (DSRM) as proposed by Peffers et al. [11]. The DSRM was selected because it provides a structured, chronological process for creating and evaluating IT artifacts to solve specific organizational problems. The research procedure is divided into four distinct phases: problem identification, objective definition, design and development, and demonstration/evaluation.

## System Architecture Design

The system architecture was designed to ensure scalability and modularity. As shown in Fig. 1, the solution comprises four primary layers: the User Interface (WhatsApp and Web Dashboard), the Application Logic (Backend API and Scraper), the AI & Retrieval Layer (RAG Pipeline), and the Data Layer (PostgreSQL with pgvector).

[Insert Fig. 1 here: System Architecture Diagram showing the interaction between WhatsApp, Backend, RAG Pipeline, and Database]
Fig. 1. High-level System Architecture of the PPID Information Service.

The backend is containerized using Docker to facilitate consistent deployment. The core logic is implemented in Python using FastAPI, which orchestrates the flow of data between the user interfaces and the AI components.

## Data Collection and Processing Procedure

The data collection process focuses on gathering public information documents from the official PPID website. This process is automated using a custom scraper. The procedure for data processing is as follows:

1.  **Acquisition**: The scraper navigates the target website and downloads relevant documents (PDFs) and metadata.
2.  **Text Extraction**: For standard PDFs, text is extracted directly. For scanned documents, an OCR module converts images to text.
3.  **Chunking**: The extracted text is segmented into smaller, semantically meaningful chunks to optimize retrieval.
4.  **Embedding**: Each chunk is converted into a vector embedding using the BGE-M3 model.
5.  **Indexing**: Embeddings are stored in the PostgreSQL database and indexed using `pgvector` for efficient similarity search.

## Retrieval-Augmented Generation (RAG) Workflow

The core functionality of the chatbot relies on the RAG workflow, which allows the system to answer queries based on the knowledge base. The workflow is described in Algorithm 1.

**Algorithm 1**
**RAG Query Processing**

```text
function process_query(user_query):
    # Step 1: Vectorize the user's query
    query_vector = embedding_model.encode(user_query)
    
    # Step 2: Retrieve relevant context
    context_chunks = database.similarity_search(query_vector, limit=5)
    
    # Step 3: Construct the prompt
    system_prompt = "You are a helpful assistant for PPID. Answer based on the context."
    augmented_prompt = system_prompt + "\nContext: " + context_chunks + "\nQuestion: " + user_query
    
    # Step 4: Generate response
    response = llm_model.generate(augmented_prompt)
    
    return response
```

This process ensures that the Large Language Model (LLM) receives specific, relevant information to ground its responses, thereby reducing hallucinations and increasing accuracy.

## Evaluation Method

The system evaluation is conducted to measure functional correctness and retrieval accuracy.

### Functional Testing
Functional testing verifies that all system components operate as expected. The test cases cover the primary use cases defined in the project requirements. Table 1 outlines the functional test scenarios.

TABLE 1
Functional Test Scenarios

| ID | Test Case | Expected Result |
| :--- | :--- | :--- |
| TC1 | User Login | Admin is redirected to the dashboard upon valid credentials. |
| TC2 | WhatsApp Inquiry | Chatbot responds to a public information query. |
| TC3 | Document Retrieval | Chatbot provides a link to the requested document. |
| TC4 | Scraper Execution | Knowledge base is updated with new data from the source. |

### Retrieval Accuracy Evaluation
To evaluate the effectiveness of the RAG pipeline, we measure the relevance of the retrieved documents and the accuracy of the generated answers. A set of 20 standard questions related to public information was used. The results were evaluated by human reviewers who rated the responses as "Accurate," "Partially Accurate," or "Inaccurate."

## References (for author convenience)
[11] K. Peffers, T. Tuunanen, M. A. Rothenberger, and S. Chatterjee, "A Design Science Research Methodology for Information Systems Research," Journal of Management Information Systems, vol. 24, no. 3, pp. 45–77, 2007.
