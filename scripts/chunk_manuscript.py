
import re

def process_manuscript():
    input_file = "/home/faishal/chatbot-whatsapp-ppid/Naskah Ilmiah.md"
    output_file = "/home/faishal/chatbot-whatsapp-ppid/paraphrase_chunks.md"
    
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    cleaned_lines = []
    skip_mode = False
    
    # Simple state machine to filter out unwanted content
    for line in lines:
        stripped = line.strip()
        
        # Skip Metadata at the start (Authors, Abstract, etc.)
        if "Universitas Airlangga" in stripped or "Corresponding author" in stripped or "@fst.unair.ac.id" in stripped:
            continue
        if stripped.startswith('**Enhancing Public Information'):
            continue
        if stripped.startswith('**Muhammad Faishal'):
            continue
        if "Publisher’s Note" in stripped:
            skip_mode = True
        
        # Skip Tables (lines starting with |)
        if stripped.startswith('|'):
            continue
            
        # Skip Images/Figures (Markdown image syntax or Figure Captions)
        if stripped.startswith('![') or stripped.startswith('Fig.'):
            continue
            
        # Skip Algorithm blocks
        if stripped.startswith('**Algorithm') or stripped.startswith('function process_query'):
            continue
        if "query_vector" in stripped or "system_prompt" in stripped or "augmented_prompt" in stripped:
            continue
        if "return response" in stripped or "# Step" in stripped:
            continue
            
        # Skip end matter
        if stripped.startswith('**Author Contributions**') or \
           stripped.startswith('**Funding**') or \
           stripped.startswith('**Acknowledgments**') or \
           stripped.startswith('**Conflicts of Interest**') or \
           stripped.startswith('**Data Availability**') or \
           stripped.startswith('**Informed Consent**') or \
           stripped.startswith('**Institutional Review Board Statement**') or \
           stripped.startswith('**Animal Subjects**') or \
           stripped.startswith('**ORCID**') or \
           stripped == 'References' or \
           stripped.startswith('[1] Law of'): # Start of refs
             skip_mode = True
             
        if skip_mode:
            continue
            
        # Add to content if it's substantial text
        if len(stripped) > 0:
            cleaned_lines.append(stripped)


    
    # Check if cleaned_lines is empty
    if not cleaned_lines:
        print("Warning: No text found after filtering!")
        return

    # Let's combine all text first, then split smartly.
    # cleaned_lines contains the filtered lines.
    full_text = " ".join(cleaned_lines)
    
    # Split into sentences (rudimentary)
    # We want to enable re-joining.
    # regex split by (. ) or (\n)
    
    # Approach: Split by whitespace to get words.
    words = full_text.split()
    
    chunks = []
    current_chunk_words = []
    MAX_WORDS = 250 # Safe margin below 300
    
    for word in words:
        current_chunk_words.append(word)
        
        if len(current_chunk_words) >= MAX_WORDS:
            # Check for sentence ending punctuation to make a clean cut if possible
            # But don't look too far ahead.
            # If current word ends with ., ?, ! let's break here.
            # If not, we might check if we are just slightly over.
            
            if word.endswith('.') or word.endswith('?') or word.endswith('!') or word.endswith(':'):
                chunks.append(" ".join(current_chunk_words))
                current_chunk_words = []
            elif len(current_chunk_words) >= 300:
                 # Hard limit reached, forcing break
                 chunks.append(" ".join(current_chunk_words))
                 current_chunk_words = []
    
    if current_chunk_words:
        chunks.append(" ".join(current_chunk_words))
        
    # Write output
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(f"# Manuscript Chunks for Paraphrasing\n")
        f.write(f"Total Source Words: {len(words)}\n")
        f.write(f"Total Chunks: {len(chunks)}\n\n")
        
        for i, chunk in enumerate(chunks, 1):
            f.write(f"--- Chunk {i} ({len(chunk.split())} words) ---\n\n")
            f.write(chunk)
            f.write("\n\n")
            
    print(f"Successfully created {len(chunks)} chunks in {output_file}")

if __name__ == "__main__":
    process_manuscript()
