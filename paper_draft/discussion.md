# Discussion

This study set out to modernize the public information service of PPID Bojonegoro by developing a RAG-based chatbot system. The results demonstrate that the proposed system effectively automates the handling of information requests and significantly improves the accessibility of local government documents. The functional testing confirmed that the integration of WhatsApp with a vector-based retrieval backend creates a seamless user experience, allowing citizens to access complex regulatory information through simple natural language queries.

## Comparison with Previous Studies

The findings of this research align with and extend recent developments in e-government automation. While previous studies in Indonesia [7], [8] have successfully deployed chatbots for public services, they primarily relied on rule-based systems or basic NLU platforms like Botpress. These systems often struggle with the dynamic and unstructured nature of government documents. In contrast, our implementation of a RAG pipeline utilizing the BGE-M3 embedding model allows for semantic search across unstructured PDFs and images, offering a significant improvement in retrieval flexibility and accuracy. This supports the argument by [2] and [3] that LLMs, when augmented with external knowledge, can provide more reliable and context-aware responses in public sector applications.

## Contextualization of Findings

The high accuracy rate (85%) observed in our evaluation suggests that open-source LLMs (such as Qwen2.5vl and Llama 3.2) are viable alternatives to proprietary models for resource-constrained local governments. By leveraging `pgvector` for efficient indexing, the system addresses the critical need for cost-effective yet powerful information retrieval tools. This contributes to the broader body of knowledge on "AI for Public Good" [12], demonstrating that advanced AI technologies can be democratized to enhance transparency at the local level.

## Limitations

Despite the promising results, this study has several limitations. First, the retrieval accuracy is heavily dependent on the quality of the OCR process; scanned documents with poor resolution or handwritten notes remain a challenge for text extraction. Second, while the average response time of 2.3 seconds is acceptable, it may increase under high concurrent load, necessitating further optimization of the inference infrastructure. Third, although RAG reduces hallucinations, there is still a non-zero risk of the LLM generating plausible but incorrect information if the retrieved context is ambiguous.

## Recommendations

Based on these findings, we recommend that future researchers explore the integration of multi-modal capabilities to allow users to query using images or voice notes, further increasing accessibility. Additionally, we suggest investigating hybrid retrieval approaches that combine keyword-based search (BM25) with semantic search to improve robustness against specific terminology often found in legal documents. For practical implementation, government agencies should prioritize the digitization of legacy documents into machine-readable formats to maximize the effectiveness of such AI-driven systems.
