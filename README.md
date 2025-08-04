# Document Processing & Vector Search System

A comprehensive Python application for document processing, semantic chunking, embedding generation, and AI-powered search using OpenAI and MongoDB Atlas Vector Search.

## Features

- **Multi-format Document Support**: PDF, DOC, DOCX, TXT
- **Intelligent Text Chunking**: Semantic-aware text splitting with overlap
- **OpenAI Integration**: Text embeddings and GPT-powered answer generation
- **Vector Search**: MongoDB Atlas Vector Search for semantic similarity
- **RESTful API**: FastAPI-based endpoints for upload and search
- **Production Ready**: Comprehensive error handling, logging, and validation

## Quick Start

### Prerequisites

- Python 3.11+
- MongoDB Atlas cluster with Vector Search enabled
- OpenAI API key

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd document-processor
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configurations
```

4. Create MongoDB Atlas Vector Search Index:
```bash
python scripts/setup_vector_index.py
```

### Running the Application

1. Start the server:
```bash
python main.py
```

2. Access the API documentation:
```
http://localhost:8000/docs
```

## API Endpoints

### Upload Document
```bash
POST /api/v1/upload
Content-Type: multipart/form-data

curl -X POST "http://localhost:8000/api/v1/upload" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@document.pdf"
```

### Search Documents
```bash
POST /api/v1/search
Content-Type: application/json

{
  "query": "What is artificial intelligence?",
  "limit": 5,
  "documentIds": ["optional-filter"],
  "fileTypes": ["optional-filter"]
}
```

### List Documents
```bash
GET /api/v1/documents
```

### Delete Document
```bash
DELETE /api/v1/documents/{document_id}
```

## Configuration

Key environment variables:

- `MONGODB_URL`: MongoDB Atlas connection string
- `OPENAI_API_KEY`: OpenAI API key
- `EMBEDDING_MODEL`: OpenAI embedding model (default: text-embedding-3-small)
- `CHAT_MODEL`: OpenAI chat model (default: gpt-3.5-turbo)
- `CHUNK_SIZE`: Text chunk size (default: 1000)
- `CHUNK_OVERLAP`: Chunk overlap size (default: 100)

## MongoDB Schema

The system uses a single collection `DocumentEmbedding` with this structure:

```json
{
  "_id": ObjectId,
  "documentId": "string",
  "fileName": "string", 
  "content": "string",
  "embedding": [float],
  "chunkIndex": number,
  "metadata": {
    "fileType": "string",
    "fileSize": number,
    "chunkSize": number,
    "pageNumber": number,
    "startPosition": number,
    "endPosition": number
  },
  "createdAt": Date
}
```

## Testing

Run tests:
```bash
pytest tests/
```

Run system test:
```bash
python scripts/test_system.py
```

## Docker Deployment

```bash
docker-compose up -d
```

## Architecture

The system follows a modular architecture:

- **API Layer**: FastAPI endpoints for HTTP requests
- **Service Layer**: Business logic for document processing and search
- **Data Layer**: MongoDB operations and models
- **External APIs**: OpenAI for embeddings and chat completions

## Performance Considerations

- Batch processing for embeddings (up to 20 chunks per batch)
- Connection pooling for MongoDB
- Async/await for I/O operations
- Configurable chunk sizes for memory optimization
- Rate limiting and retry logic for OpenAI API

## Security

- File type validation (extension + MIME type)
- File size limits
- Input sanitization
- Error message sanitization
- CORS configuration

## Monitoring

- Structured logging with Loguru
- Processing time tracking
- Token usage monitoring
- Health check endpoints

## Troubleshooting

### Common Issues

1. **Vector Search Not Working**
   - Ensure MongoDB Atlas Vector Search index is created
   - Verify index name matches configuration
   - Check embedding dimensions (1536 for text-embedding-3-small)

2. **OpenAI API Errors**
   - Verify API key is valid
   - Check rate limits and quotas
   - Ensure sufficient credits

3. **File Upload Issues**
   - Check file size limits
   - Verify supported file types
   - Ensure proper MIME type detection

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

MIT License# py-mongo-rag
# py-mongo-rag-openai
