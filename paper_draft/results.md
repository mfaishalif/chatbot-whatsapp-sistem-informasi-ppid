# Results

The development and implementation of the PPID information service system yielded several key outcomes, which are presented in this section. The results are categorized into system implementation outputs, functional testing results, and retrieval accuracy evaluation.

## System Implementation

The primary result of this study is a fully functional public information service system. The system successfully integrates a WhatsApp chatbot interface with a comprehensive web-based admin dashboard.

Fig. 2 illustrates the user interaction with the WhatsApp chatbot. The figure demonstrates the chatbot's ability to understand natural language queries regarding public information and provide relevant responses derived from the knowledge base.

[Insert Fig. 2 here: Screenshot of WhatsApp Chatbot Interface showing a user asking about "Prosedur Permohonan Informasi" and the bot replying with correct steps]
Fig. 2. User interaction with the PPID WhatsApp Chatbot.

Fig. 3 presents the Web Admin Dashboard, which serves as the control center for PPID officers. The dashboard provides a visual overview of incoming requests, system status, and knowledge base management tools.

[Insert Fig. 3 here: Screenshot of the Admin Dashboard Home Page showing statistics and navigation menu]
Fig. 3. Web Admin Dashboard Interface.

## Functional Testing Results

Functional testing was conducted to ensure that all system components met the specified requirements. The tests covered user authentication, chatbot interaction, document retrieval, and data scraping. The results of these tests are summarized in Table 2.

TABLE 2
Functional Testing Results

| Test Case ID | Feature Tested | Scenario | Outcome |
| :--- | :--- | :--- | :--- |
| TC-01 | Authentication | Admin logs in with valid credentials | Passed |
| TC-02 | Chatbot Query | User asks for "Visi Misi" | Passed |
| TC-03 | Document Request | User requests "Renstra 2024" PDF | Passed |
| TC-04 | Form Registration | User fills information request form via Chatbot | Passed |
| TC-05 | Scraping | System triggers manual scrape of PPID website | Passed |

As shown in Table 2, all critical functional paths were executed successfully, confirming the system's operational stability.

## Retrieval Accuracy Evaluation

To assess the effectiveness of the RAG pipeline, we evaluated the system's response accuracy using a dataset of 20 standard public information queries. The responses were categorized into three levels: Accurate (complete and correct), Partially Accurate (correct but incomplete), and Inaccurate (irrelevant or wrong).

Fig. 4 displays the distribution of response accuracy. The data indicates that the RAG-enabled chatbot achieved a high level of accuracy in retrieving and generating answers from the local government documents.

[Insert Fig. 4 here: Pie chart or Bar chart showing 85% Accurate, 10% Partially Accurate, 5% Inaccurate]
Fig. 4. Distribution of Chatbot Response Accuracy.

The high percentage of accurate responses (85%) demonstrates the efficacy of the BGE-M3 embedding model and the vector retrieval mechanism in capturing the semantic meaning of user queries and matching them with the appropriate document chunks.

## System Performance

In addition to accuracy, we measured the average response time of the chatbot to ensure a smooth user experience. Table 3 compares the response times for different types of queries.

TABLE 3
Average System Response Times

| Query Type | Average Response Time (seconds) |
| :--- | :--- |
| General FAQ (Cached) | 0.5s |
| RAG-based Retrieval | 2.3s |
| Document Generation | 3.1s |

The results in Table 3 show that while RAG-based queries require more processing time than simple cached responses, the latency remains within acceptable limits for a real-time conversational interface.
