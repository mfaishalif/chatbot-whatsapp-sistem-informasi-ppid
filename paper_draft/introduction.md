# Introduction

The transparency of public information is a fundamental pillar of good governance, ensuring that citizens have access to data and documents held by public agencies. In Indonesia, this right is guaranteed by Law No. 14 of 2008 concerning Public Information Openness (UU KIP), which mandates every public agency to appoint a Documentation and Information Management Officer (PPID) [1]. PPID plays a crucial role in managing, storing, and serving public information requests. However, the traditional implementation of PPID services often faces significant challenges, including limited service hours, manual data retrieval processes, and the increasing volume of unstructured documents, which can lead to slow response times and reduced public satisfaction.

To address these challenges, governments worldwide are increasingly adopting Artificial Intelligence (AI) technologies to enhance public service delivery. In particular, chatbots have emerged as a popular tool for automating interactions and providing 24/7 assistance. Recent studies have highlighted the potential of Large Language Models (LLMs) and Retrieval-Augmented Generation (RAG) to revolutionize e-government services by enabling more natural and accurate information retrieval [2], [3]. For instance, modular RAG-based architectures have been proposed to deploy LLM assistants that can handle complex queries with high transparency and ethical standards [4]. Furthermore, the integration of vector databases with LLMs has shown promise in reducing hallucinations—a common issue in generative AI—by grounding responses in authoritative external data sources, which is critical for maintaining trust in public sector applications [5], [6].

Despite these global advancements, the implementation of advanced AI chatbots in the context of Indonesian local government remains limited. Existing research on chatbots for public services in Indonesia predominantly focuses on rule-based systems or basic Natural Language Understanding (NLU) platforms like Botpress, which often lack the flexibility to handle complex, context-dependent queries or retrieve specific information from large repositories of unstructured documents [7], [8]. While some studies have explored chatbots for village administration or health services [9], [10], there is a scarcity of research addressing the specific needs of PPID, particularly in leveraging state-of-the-art RAG pipelines with open-source LLMs to query local regulatory documents (e.g., decrees, regulations) effectively.

This study aims to bridge this gap by developing a modern, efficient public information service system for PPID Bojonegoro. We propose a comprehensive solution consisting of two main components: an intelligent WhatsApp Chatbot for public interaction and a web-based Admin Dashboard for content management. Unlike previous approaches, our system integrates a sophisticated RAG pipeline utilizing the BGE-M3 embedding model, pgvector for vector storage, and the Qwen2.5vl and Llama 3.2 models to provide accurate, context-aware responses and instant document retrieval.

The specific contributions of this manuscript are as follows:
1.  We propose a robust architecture for a local government public information system that integrates a WhatsApp interface with a RAG-powered backend, ensuring high accessibility and ease of use for citizens.
2.  We demonstrate the practical implementation of a retrieval system capable of indexing and querying unstructured government documents (PDFs, images) using Optical Character Recognition (OCR) and vector embeddings, significantly improving information accessibility.
3.  We evaluate the system's performance in terms of response accuracy and retrieval relevance, providing insights into the feasibility of deploying open-source LLMs for public sector applications in resource-constrained environments.

## References (for author convenience)
[1] Law of the Republic of Indonesia No. 14 of 2008 concerning Public Information Openness.
[2] "Modular and Reproducible Architectures for E-Government," MDPI, Sep. 2024.
[3] "Automation of Local Government Services using LLMs and RAG," ResearchGate, Nov. 2024.
[4] "Boosting Efficiency in State and Local Government with RAG," AWS Public Sector Blog, Sep. 2024.
[5] "Reducing LLM Hallucinations in Public Sector Applications," arXiv, Nov. 2024.
[6] "RAG Systems for Public Sector Management," Datategy, 2025.
[7] "Perancangan Chatbot Sebagai Sarana Penyebaran Informasi Publik PPID," UMPO, 2023.
[8] "Chatbot for E-Government Services in Indonesia," J-Innovative, 2023.
[9] "Chatbot for Village Administration Services," IJCS, 2023.
[10] "AI Chatbot for Public Health Services in Indonesia," Online Journals, 2023.
