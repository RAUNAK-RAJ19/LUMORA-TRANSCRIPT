from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv
from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarizer import summarize, generate_title
from core.extractor import extract_action_items, extract_key_decisions, extract_questions, extract_key_talks
from core.rag_engine import build_rag_chain, ask_question


load_dotenv()

def run_pipeline(source: str, language: str = "english") -> dict:
    print("Starting AI Video Assistant...")

    chunks = process_input(source)

    transcript = transcribe_all(chunks, language)
    print(f"Raw transcription (first 300 characters): {transcript[:300]}")

    print("Running parallel AI insights & RAG index generation...")
    import time
    with ThreadPoolExecutor(max_workers=5) as executor:
        future_title = executor.submit(generate_title, transcript)
        time.sleep(0.15)
        future_summary = executor.submit(summarize, transcript)
        time.sleep(0.15)
        future_action = executor.submit(extract_action_items, transcript)
        time.sleep(0.15)
        future_decisions = executor.submit(extract_key_decisions, transcript)
        time.sleep(0.15)
        future_questions = executor.submit(extract_questions, transcript)
        time.sleep(0.15)
        future_talks = executor.submit(extract_key_talks, transcript)
        time.sleep(0.15)
        future_rag = executor.submit(build_rag_chain, transcript)

        title = future_title.result()
        summary = future_summary.result()
        action_item = future_action.result()
        decisions = future_decisions.result()
        questions = future_questions.result()
        key_talks = future_talks.result()
        rag_chain = future_rag.result()

    return {
        "title": title,
        "transcript": transcript,
        "summary": summary,
        "action_items": action_item,
        "key_decisions": decisions,
        "open_questions": questions,
        "key_talks": key_talks,
        "rag_chain": rag_chain,
    }

if __name__ == "__main__":
    # CLI entry point
    source = input("Enter YouTube URL or local file path: ").strip()
    language = input("Language (english/hinglish): ").strip() or "english"
    result = run_pipeline(source, language)

    print("\n" + "=" * 60)
    print(f"📌 Title: {result['title']}")
    print(f"\n📋 Summary:\n{result['summary']}")
    print(f"\n✅ Action Items:\n{result['action_items']}")
    print(f"\n🔑 Key Decisions:\n{result['key_decisions']}")
    print(f"\n❓ Open Questions:\n{result['open_questions']}")
    print("=" * 60)

    # Phase 2 — Chat with your meeting via RAG
    print("\n💬 Chat with your meeting (type 'exit' to quit)\n")
    rag_chain = result["rag_chain"]
    while True:
        question = input("You: ").strip()
        if question.lower() in ["exit", "quit", "q"]:
            print("👋 Goodbye!")
            break
        if not question:
            continue
        answer = ask_question(rag_chain, question)
        print(f"\n🤖 Assistant: {answer}\n")