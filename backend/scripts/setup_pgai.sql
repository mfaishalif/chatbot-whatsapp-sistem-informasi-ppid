-- Enable extensions
CREATE EXTENSION IF NOT EXISTS ai CASCADE;
CREATE EXTENSION IF NOT EXISTS vector CASCADE;

-- Configure Ollama provider (pointing to internal Docker network)
-- Note: We use 'bge_m3_docker' as the model name in pgai
SELECT ai.create_ollama_embedding_model(
    'bge_m3_docker',
    'bge-m3:latest',
    1024,
    base_url => 'http://ollama:11434'
);

-- Create vectorizer for TextContent
-- We use the 'formatted_rag_text' column which is populated by the backend
SELECT ai.create_vectorizer(
    'text_content'::regclass,
    embedding => ai.embedding_ollama('bge_m3_docker', 1024),
    chunking => ai.chunking_recursive_character_text_splitter('formatted_rag_text')
);

-- Create vectorizer for ImageContent
SELECT ai.create_vectorizer(
    'image_content'::regclass,
    embedding => ai.embedding_ollama('bge_m3_docker', 1024),
    chunking => ai.chunking_recursive_character_text_splitter('formatted_rag_text')
);

-- Create vectorizer for DocumentContent
SELECT ai.create_vectorizer(
    'document_content'::regclass,
    embedding => ai.embedding_ollama('bge_m3_docker', 1024),
    chunking => ai.chunking_recursive_character_text_splitter('formatted_rag_text')
);
