import fitz  # PyMuPDF
from transformers import pipeline

def extract_topics_from_pdf(pdf_path, chunk_size=500):
    """
    Extracts topics from a PDF by detecting headings.
    Falls back to fixed-size chunking if no headings are found.
    
    Args:
        pdf_path (str): Path to the PDF file.
        chunk_size (int): Max number of words per topic if fallback is used.
    
    Returns:
        List of dict: [{"title": "Topic 1", "content": "..."}]
    """
    doc = fitz.open(pdf_path)
    topics = []
    current_topic = {"title": "Introduction", "content": ""}
    
    # Keywords to detect headings
    heading_keywords = ["chapter", "section", "topic", "introduction", "conclusion", "summary"]

    for page in doc:
        blocks = page.get_text("blocks")  # get text blocks with font size info
        for block in blocks:
            text = block[4].strip()
            if not text:
                continue
            
            # Check if block looks like a heading
            if any(k in text.lower() for k in heading_keywords) or len(text.split()) < 6:
                # Save previous topic if it has content
                if current_topic["content"]:
                    topics.append(current_topic)
                
                # Start new topic
                current_topic = {"title": text, "content": ""}
            else:
                current_topic["content"] += " " + text

    # Add last topic
    if current_topic["content"]:
        topics.append(current_topic)

    # ✅ Fallback: if no headings found, split into fixed chunks
    if len(topics) <= 1:
        text = " ".join([t["content"] for t in topics])
        words = text.split()
        topics = []
        for i in range(0, len(words), chunk_size):
            chunk = " ".join(words[i:i+chunk_size])
            topics.append({"title": f"Topic {len(topics)+1}", "content": chunk})

    return topics

summarizer = pipeline("summarization", model="t5-small")

summaries = []
# 🔹 Example usage:
pdf_path = "/Users/sukuna/Projects/college/static/sample.pdf"
topics = extract_topics_from_pdf(pdf_path)
# for i, t in enumerate(topics[:5]):  # show first 5 topics
print(topics)
for i, t in enumerate(topics):  # show first 5 topics
    print(i)
    summary = summarizer(t['content'], max_length=120, min_length=30, do_sample=False)
    summaries.append(summary[0]['summary_text'])
    print(f"\n--- {t['title']} ---\n{t['content'][:300]}...")

print(summaries)
# frontend = "*"
# tools = "*"
# pymupdf = "*"
# transformers = "*"