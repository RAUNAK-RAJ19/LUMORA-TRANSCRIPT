import os
import time
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.runnables import RunnablePassthrough, RunnableLambda


def get_llm():
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        groq_api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.3,
    )


def invoke_with_retry(chain, input_data, max_retries=3, initial_delay=2.0):
    for attempt in range(max_retries):
        try:
            return chain.invoke(input_data)
        except Exception as e:
            err_str = str(e).lower()
            if ("429" in err_str or "rate limit" in err_str or "503" in err_str or "overloaded" in err_str) and attempt < max_retries - 1:
                sleep_time = initial_delay * (2 ** attempt)
                print(f"⚠️ Groq API busy/rate-limited (Attempt {attempt+1}/{max_retries}). Retrying in {sleep_time}s...")
                time.sleep(sleep_time)
            else:
                raise e


def split_transcript(transcript: str) -> list:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=20000,
        chunk_overlap=1000
    )
    return splitter.split_text(transcript)


def summarize(transcript: str) -> str:
    llm = get_llm()
    
    # If transcript is under ~80k characters (~15k words), do fast single-pass summarization
    if len(transcript) <= 80000:
        single_prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                "You are an expert meeting summarizer. Generate a clear, structured, and comprehensive "
                "professional meeting summary in bullet points based on the provided video transcript. "
                "Highlight key themes, core ideas, and important takeaways.",
            ),
            ("human", "{text}"),
        ])
        chain = single_prompt | llm | StrOutputParser()
        return invoke_with_retry(chain, {"text": transcript})

    # For extremely long transcripts (>80k chars), use chunked map-reduce
    map_prompt = ChatPromptTemplate.from_messages([
        ("system", "Summarize this portion of a transcript concisely."),
        ("human", "{text}"),
    ])
    map_chain = map_prompt | llm | StrOutputParser()
    chunks = split_transcript(transcript)
    chunk_summaries = [invoke_with_retry(map_chain, {"text": chunk}) for chunk in chunks]
    combined = "\n\n".join(chunk_summaries)
    
    combined_prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "You are an expert meeting summarizer. Combine these partial summaries "
            "into one final professional meeting summary in bullet points.",
        ),
        ("human", "{text}"),
    ])
    combined_chain = combined_prompt | llm | StrOutputParser()
    return invoke_with_retry(combined_chain, {"text": combined})


def generate_title(transcipt: str) -> str:
    llm = get_llm()

    title_chain = (
        ChatPromptTemplate.from_messages([
            (
                "system",
                "Based on the meeting transcript, generate a short professional meeting title "
                "(max 8 words). Only return the title, nothing else.",
            ),
            ("human", "{text}"),
        ])
        | llm
        | StrOutputParser()
    )
    return invoke_with_retry(title_chain, {"text": transcipt[:2000]})