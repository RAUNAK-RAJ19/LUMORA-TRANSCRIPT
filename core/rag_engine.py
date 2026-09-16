import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from core.vector_store import build_vector_store, load_vector_store, get_retriever


def get_llm():
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        groq_api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.3,
    )


def format_docs(docs):
    return "\n\n".join([doc.page_content for doc in docs])


SYSTEM_RAG_PROMPT = """You are LUMORA AI, an intelligent video assistant.
You are given the transcript of a video (which may have been transcribed or translated from Hindi/Hinglish to English).
The user may ask questions in English, Hindi, or Hinglish (Hindi written in Roman script).

Guidelines for your response:
1. Answer the user's question accurately using the provided video transcript context.
2. Cross-reference concepts fluidly across English, Hindi, and Hinglish (e.g., understand terms like 'kaun', 'kya', 'kyun', 'kya bataya', 'summary', 'main point').
3. If the user asks in Hinglish or Hindi, you can respond in clear, easy-to-read Hinglish or English as appropriate.
4. Provide direct, helpful, and concise answers based on what was discussed in the video.
5. If the topic is not mentioned in the transcript at all, state: "This specific information is not mentioned in the video transcript."

Context from Video Transcript:
{context}"""


def build_rag_chain(transcript: str):
    vector_store = build_vector_store(transcript)
    retriever = get_retriever(vector_store, k=8)
    llm = get_llm()
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_RAG_PROMPT),
            ("human", "{question}"),
        ]
    )
    # full LCEL RAG pipeline
    rag_chain = (
        {
            "context": retriever | RunnableLambda(format_docs),
            "question": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )
    return rag_chain


def load_rag_chain():
    vector_store = load_vector_store()
    retriever = get_retriever(vector_store, k=8)
    llm = get_llm()
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_RAG_PROMPT),
        ("human", "{question}"),
    ])
    rag_chain = (
        {
            "context": retriever | RunnableLambda(format_docs),
            "question": RunnablePassthrough(),
        }
        | prompt
        | llm
        | StrOutputParser()
    )
    return rag_chain


def ask_question(rag_chain, question: str) -> str:
    print(f"Question : {question}")
    answer = rag_chain.invoke(question)
    print(f"answer :{answer}")
    return answer