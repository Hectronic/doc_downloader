import argparse
import os
import sys
import glob
from gpt4all import GPT4All

def load_model():
    print("Loading LLM Model (Orca Mini 3B)...")
    try:
        model = GPT4All("orca-mini-3b-gguf2-q4_0.gguf")
        return model
    except Exception as e:
        print(f"Error loading model: {e}")
        return None

def update_summary(model, country_name, current_summary, filename, new_content):
    """Iterative Step: Update the current summary with new information."""
    print(f"Refining summary with: {filename}...")
    
    # Context Management:
    # We need to fit: System Prompt + Current Summary + New Content + Output < Context Window (2048)
    # Estimate:
    # Summary: up to 800 tokens (~3200 chars)
    # New Content: up to 800 tokens (~3200 chars)
    # Prompt: 100 tokens
    # Output: 400 tokens
    
    max_summary_chars = 4000
    max_new_content_chars = 3000
    
    if len(current_summary) > max_summary_chars:
        # If summary gets too huge, we risk cutting off the latest info, 
        # but for an executive summary it shouldn't be that long.
        current_summary = current_summary[:max_summary_chars]
        
    if len(new_content) > max_new_content_chars:
        new_content = new_content[:max_new_content_chars] + "...[Truncated]"

    # If this is the FIRST pass (empty summary), straightforward summarization
    if not current_summary.strip():
        instruction = f"Summarize this document about {country_name} into a structured Executive Dossier. Use sections: Politics, Economy, Society, Logistics."
        context_input = f"### Document ({filename}):\n{new_content}"
    else:
        instruction = f"Update the existing Executive Dossier about {country_name} by integrating new information from {filename}. Keep the structure (Politics, Economy, Society). Do NOT repeat existing facts, just refine and add missing details."
        context_input = f"### Current Dossier:\n{current_summary}\n\n### New Information ({filename}):\n{new_content}"

    prompt = f"""
### Instruction:
{instruction}
Keep the output professional, cohesive, and under 600 words.

{context_input}

### Response:
"""
    output = model.generate(prompt, max_tokens=600, temp=0.6)
    return output

def main():
    parser = argparse.ArgumentParser(description="Generate Executive Summary (Iterative).")
    parser.add_argument('--term', required=True, help="Country Name")
    parser.add_argument('--output', required=True, help="Absolute path to output directory containing dossiers")
    args = parser.parse_args()
    
    if not os.path.exists(args.output):
        print("Output directory does not exist.")
        sys.exit(1)
        
    # 1. Load Model (Once)
    model = load_model()
    if not model:
        sys.exit(1)
        
    # 2. Find Files
    files = glob.glob(os.path.join(args.output, "*.md"))
    
    # Optimization: Sort files to build context logically.
    # Wikipedia/Factbook first (General Base), then specialized (Economy, Health, Reports).
    def sort_key(filepath):
        fname = os.path.basename(filepath)
        if "factbook" in fname: return 0
        if "wikipedia" in fname: return 1
        if "wb_data" in fname: return 2
        if "who" in fname: return 3
        if "reliefweb" in fname: return 4
        if "wikivoyage" in fname: return 5
        return 10
        
    files.sort(key=sort_key)
    
    print(f"Found {len(files)} documents to process. Order: {[os.path.basename(f) for f in files]}")
    
    current_summary = ""
    
    # 3. Iterative Refinement Loop
    for file_path in files:
        filename = os.path.basename(file_path)
        
        # Skip self or error logs
        if "executive_summary" in filename or "error" in filename.lower():
            continue
            
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            
        # Skip empty files
        if not content.strip() or len(content) < 50:
            continue
            
        new_summary = update_summary(model, args.term, current_summary, filename, content)
        
        # Safety check: If model fails or returns empty, keep old summary
        if new_summary and len(new_summary) > 50:
            current_summary = new_summary
        else:
            print(f"Warning: Model returned empty update for {filename}. Keeping previous state.")

    if not current_summary:
        print("No summary generated.")
        sys.exit(0)

    # 4. Save Final
    output_file = os.path.join(args.output, "executive_summary.md")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(f"# Executive Dossier: {args.term}\n")
        f.write(f"*Mode: AI-Generated (Iterative Refinement)*\n\n")
        f.write(current_summary)
        
    print(f"Executive Summary saved to {output_file}")

if __name__ == "__main__":
    main()
