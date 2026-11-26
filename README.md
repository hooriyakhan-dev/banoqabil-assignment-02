# Bano Qabil AI Assistant – RAG Chatbot

An AI-powered chatbot that answers questions about the **Bano Qabil program** using information collected from the official Bano Qabil website.

This project uses **Retrieval-Augmented Generation (RAG)** to retrieve relevant information from a knowledge base before generating answers.

## Project Overview

The Bano Qabil AI Assistant helps users find information about the Bano Qabil program, courses, admissions, and other related topics.

Instead of relying only on the language model's general knowledge, the chatbot retrieves relevant content from the Bano Qabil website knowledge base and uses it to generate grounded answers.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core application |
| LangChain | RAG pipeline |
| Google Gemini Embeddings | Text embeddings |
| Pinecone | Vector database |
| Groq API | Language model |
| FastAPI | Backend API |
| React | Frontend interface |
| Vercel | Deployment |

## How RAG Works

The application follows these steps:

1. **Data Collection:** Collects information from the official Bano Qabil website.
2. **Text Splitting:** Divides the collected website content into smaller chunks.
3. **Embedding Generation:** Converts text chunks into numerical vectors using Google Gemini.
4. **Vector Storage:** Stores embeddings in Pinecone.
5. **Retrieval:** Finds relevant chunks based on the user's question.
6. **Answer Generation:** Sends the retrieved context to the Groq language model to generate an answer.

## Knowledge Base

The knowledge base was created using content from the official Bano Qabil website.

- Source: https://banoqabil.pk/
- Total website pages with text: **51**
- Total generated text chunks: **263**
- Chunk size: **1000**
- Chunk overlap: **100**

## Embeddings and Vector Database

**Embedding Model:** `models/gemini-embedding-001`

**Embedding Dimension:** `3072`

**Vector Database:** Pinecone

**Index Name:** `pdf-rag-index`

**Namespace:** `web-0b1b98de64582801`

The application uses Gemini embeddings to convert website content into vectors and stores them in Pinecone for semantic search.

## Language Model

The project uses the Groq API with the following model:

`openai/gpt-oss-20b`

The model receives relevant retrieved context and generates answers based on the available Bano Qabil information.

## Project Structure

```text
banoqabil-assignment-02/
│
├── banoqabil_kb.json
├── banoqabil_rag.py
├── chat_api.py
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/hooriyakhan-dev/banoqabil-assignment-02.git
```

### 2. Open the Project Folder

```bash
cd banoqabil-assignment-02
```

### 3. Create a Virtual Environment

**Windows:**

```cmd
python -m venv venv
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory.

Add the following variables:

```env
OPENAI_API_KEY=your_groq_api_key
GOOGLE_API_KEY=your_google_api_key
PINECONE_API_KEY=your_pinecone_api_key
```

**Note:** The `OPENAI_API_KEY` variable is used for the Groq API key because the project uses an OpenAI-compatible interface.

Never upload your `.env` file or share your API keys publicly.

### 6. Run the RAG Application

```bash
python banoqabil_rag.py
```

The application will connect to Pinecone, retrieve the indexed Bano Qabil data, and allow you to ask questions in the terminal.

Type `exit` to close the application.

## Backend API

The project also includes a FastAPI backend for connecting the chatbot to a frontend application.

Run the backend locally:

```bash
uvicorn chat_api:app --reload
```

Open the API documentation:

```text
http://127.0.0.1:8000/docs
```

### Available Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/chat` | Send questions and receive chatbot responses |
| POST | `/api/log` | Log questions and answers |

The chat endpoint streams responses using NDJSON.

## Testing and Hallucination Evaluation

The chatbot was tested with questions related to Bano Qabil.

| Test Question | Observed Result |
|---|---|
| What is Bano Qabil? | Generated an answer using retrieved Bano Qabil information |
| What is the admission deadline? | Returned "I don't know." when the information was not available in the retrieved context |

The application uses a grounding prompt to reduce unsupported answers. When relevant information is unavailable, it is instructed to respond that it does not know rather than inventing an answer.

## Live Demo

**Frontend:** https://banoqabil-assistant-ui.vercel.app/

**Backend API:** https://banoqabil-assignment-02.vercel.app/

**API Documentation:** https://banoqabil-assignment-02.vercel.app/docs

## Frontend Repository

https://github.com/hooriyakhan-dev/banoqabil-assistant-ui

## Main Assignment Repository

https://github.com/hooriyakhan-dev/banoqabil-assignment-02

## Project Objective

The objective of this project is to build an AI-powered assistant that helps users access Bano Qabil information through natural language questions using Retrieval-Augmented Generation.

---

**Developed as Bano Qabil Assignment 02.**