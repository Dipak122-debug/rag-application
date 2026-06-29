# Enterprise Knowledge Assistant Architecture

This project is a small FastAPI based RAG application.

RAG means Retrieval Augmented Generation. The application first retrieves useful text from uploaded documents, then uses that text as context for an LLM answer.

## High Level Flow

```text
User uploads PDF
      |
      v
FastAPI /upload endpoint
      |
      v
Save PDF -> Extract text -> Split into chunks -> Store chunks


User asks question
      |
      v
FastAPI /chat endpoint
      |
      v
Search stored chunks -> Build prompt -> Ask Ollama -> Return answer
```

## Application Entry Point

File: `python-rag/app.py`

This file creates the FastAPI application and registers the API controllers.

```python
app.include_router(health_router)
app.include_router(upload_router)
app.include_router(chat_router)
```

Registered route groups:

- Health routes from `controller/health_controller.py`
- Document upload routes from `controller/upload_controller.py`
- Chat routes from `controller/chat_controller.py`

When you run:

```powershell
uvicorn app:app --reload
```

Uvicorn loads `app.py`, creates the FastAPI app, and exposes the endpoints.

## Health Flow

File: `python-rag/controller/health_controller.py`

This controller is used to check whether the API is running.

Typical endpoint:

```text
GET /health
```

It returns a simple status response.

## Upload Flow

File: `python-rag/controller/upload_controller.py`

Endpoint:

```text
POST /upload
```

The upload controller receives a PDF file from Swagger or another API client.

Flow inside the endpoint:

```text
UploadFile
   |
   v
PdfService.save_file(file)
   |
   v
PdfService.extract_text(file_path)
   |
   v
ChunkService.split(text)
   |
   v
VectorRepository.save_chunks(chunks, file.filename)
   |
   v
Return upload response
```

The response includes:

```json
{
  "status": "SUCCESS",
  "fileName": "example.pdf",
  "chunksIndexed": 10
}
```

### PDF Service

File: `python-rag/services/pdf_service.py`

Responsibilities:

- Creates the upload folder if it does not exist
- Saves the uploaded PDF file to disk
- Extracts text from the PDF using `pypdf`

Important methods:

```python
save_file(file)
extract_text(file_path)
```

Current behavior:

- Files are saved under the `uploads` folder
- Text is extracted page by page
- Empty pages return an empty string

### Chunk Service

File: `python-rag/services/chunk_services.py`

Responsibilities:

- Takes large PDF text
- Splits it into smaller chunks

It uses:

```python
RecursiveCharacterTextSplitter
```

Current settings:

```python
chunk_size = 500
chunk_overlap = 50
```

Why chunking is needed:

- Full documents can be too large for the model prompt
- Smaller chunks make search faster
- Smaller chunks help send only relevant context to the model

### Vector Repository

File: `python-rag/repository/vector_repository.py`

Despite the name, this is currently not a real vector database.

Current behavior:

- Stores chunks in memory
- Searches chunks using keyword matching
- Returns matching document text and source metadata

Stored chunk shape:

```python
{
    "file_name": file_name,
    "chunk_index": index,
    "text": chunk
}
```

Search result shape:

```python
{
    "documents": ["matching text..."],
    "metadata": [
        {
            "file_name": "document.pdf",
            "chunk_index": 0
        }
    ]
}
```

Important limitation:

The repository stores data in memory. If the server restarts, uploaded chunks are lost and the PDF must be uploaded again.

## Chat Flow

File: `python-rag/controller/chat_controller.py`

Endpoint:

```text
POST /chat
```

Example request:

```json
{
  "question": "Where did Dipak graduate from?"
}
```

The controller receives the request and calls:

```python
rag_service.ask(request.question)
```

## RAG Service

File: `python-rag/services/rag_service.py`

This is the main orchestration layer for answering questions.

Flow:

```text
Question
   |
   v
VectorRepository.search(question)
   |
   v
If no documents found, return fallback answer
   |
   v
Try direct sentence extraction
   |
   v
If direct answer is found, return it
   |
   v
Build prompt with PromptService
   |
   v
Send prompt to OllamaService
   |
   v
Return answer and sources
```

### No Context Handling

If search does not find any matching document chunks, the app returns:

```text
I couldn't find this information in the uploaded documents.
```

This prevents the model from guessing when there is no document context.

### Direct Answer Handling

Before calling Ollama, the RAG service tries to find the best matching sentence from the retrieved chunks.

This is faster because it avoids LLM generation when the answer is already clearly present in the document.

Example:

Question:

```text
Where did Dipak graduate from?
```

Document sentence:

```text
Dipak graduated from Stanford University.
```

The app can return that sentence directly.

### LLM Handling

If the direct extraction does not find a good enough sentence, the app builds a prompt and sends it to Ollama.

## Prompt Service

File: `python-rag/services/prompt_service.py`

This service creates the prompt sent to the LLM.

The prompt tells the model:

- Use only the provided context
- Do not use outside knowledge
- Keep the answer short
- Return a fallback message if the answer is not present

Prompt shape:

```text
Answer the question using ONLY the context.

Context:
retrieved document chunks

Question:
user question

Answer:
```

## Ollama Service

File: `python-rag/services/ollama_service.py`

This service talks to the local Ollama model using LangChain.

Current model settings come from:

File: `python-rag/config/settings.py`

```python
OLLAMA_MODEL = "llama3"
OLLAMA_NUM_PREDICT = 80
```

Current Ollama options:

```python
temperature = 0
num_ctx = 1024
num_predict = 80
```

Meaning:

- `temperature = 0` makes answers more deterministic
- `num_ctx = 1024` limits prompt context size
- `num_predict = 80` limits answer length for faster responses

## Models

### Chat Request

File: `python-rag/models/chat_request.py`

Used by the `/chat` endpoint.

```python
class ChatRequest(BaseModel):
    question: str
```

Expected request:

```json
{
  "question": "your question here"
}
```

### Chat Response

File: `python-rag/models/chat_response.py`

Represents the expected response shape.

```python
class ChatResponse(BaseModel):
    answer: str
    sources: list[dict]
```

Current controller returns a dictionary with the same idea:

```json
{
  "answer": "answer text",
  "sources": [
    {
      "file_name": "document.pdf",
      "chunk_index": 1
    }
  ]
}
```

## Current Data Storage

The app currently has two types of storage:

### Uploaded PDF Files

PDF files are saved to:

```text
python-rag/uploads
```

### Document Chunks

Chunks are stored in memory inside `VectorRepository._chunks`.

This means:

- Upload works while the server is running
- Chat can use documents uploaded during that same server run
- Restarting the server clears all chunks
- Uploaded PDF files may still exist on disk, but their chunks are not automatically reloaded

## Current Search Behavior

The app currently uses keyword search.

Process:

1. Break question into terms
2. Remove stop words like `the`, `where`, `from`, `did`
3. Compare question terms with chunk terms
4. Score chunks by matching terms
5. Return the top matching chunks

This is simple and fast, but it is not true semantic search.

Example limitation:

Question:

```text
Did Dipak work at TCS?
```

Document:

```text
Dipak worked at Tata Consultancy Services.
```

Keyword search may not understand that `TCS` and `Tata Consultancy Services` mean the same thing unless both terms appear in the text.

## Current Limitations

- No real vector database yet
- No embeddings are used yet
- Search is keyword-based, not semantic
- Chunks are stored only in memory
- Uploaded PDF chunks are lost after server restart
- The app does not validate that uploaded files are PDFs
- The app does not handle scanned image PDFs because `pypdf` extracts text only from text-based PDFs
- Docker files are currently empty, so container deployment is not configured yet

## Recommended Next Improvements

### 1. Add Real Embeddings

Use `EmbeddingService` to convert each chunk into a numerical vector.

This allows meaning-based search instead of only keyword matching.

### 2. Add ChromaDB Persistence

Store vectors in ChromaDB so documents remain available after restart.

Better flow:

```text
PDF text -> chunks -> embeddings -> ChromaDB
```

Then chat flow:

```text
question -> question embedding -> ChromaDB similarity search -> Ollama
```

### 3. Add Better Upload Validation

Check:

- File exists
- File is PDF
- Extracted text is not empty

### 4. Add Better Error Handling

Return clean API errors for:

- Invalid files
- Empty PDFs
- Ollama not running
- Ollama model not installed

### 5. Add Persistent Startup Loading

If PDFs are already uploaded, the app could reload and re-index them when the server starts.

## Summary

This application currently works as a beginner RAG system:

```text
Upload PDF -> Extract text -> Chunk text -> Store chunks -> Ask question -> Retrieve chunks -> Answer
```

The main idea is correct, but the current search layer is basic. To make the app more intelligent, the next big step is to replace keyword search with embeddings and a real vector database such as ChromaDB.
