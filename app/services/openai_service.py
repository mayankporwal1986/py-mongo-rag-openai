import asyncio
from openai import AsyncOpenAI, AsyncAzureOpenAI
from typing import List, Union
from tenacity import retry, stop_after_attempt, wait_exponential
from loguru import logger
from config.settings import settings
import httpx


class OpenAIService:
    def __init__(self):
        # Check service type and configure client accordingly
        if settings.USE_AZURE_OPENAI:
            self.client = AsyncAzureOpenAI(
                api_key=settings.AZURE_OPENAI_API_KEY,
                api_version=settings.AZURE_OPENAI_API_VERSION,
                azure_endpoint=settings.AZURE_OPENAI_ENDPOINT
            )
            self.embedding_model = settings.AZURE_EMBEDDING_DEPLOYMENT_NAME
            self.chat_model = settings.AZURE_CHAT_DEPLOYMENT_NAME
            self.service_type = "Azure OpenAI"
            logger.info(f"Using Azure OpenAI service at {settings.AZURE_OPENAI_ENDPOINT}")

        elif settings.USE_LOCAL_OPENAI:
            # For locally hosted OpenAI-compatible APIs
            self.client = AsyncOpenAI(
                api_key=settings.LOCAL_OPENAI_API_KEY,
                base_url=settings.LOCAL_OPENAI_BASE_URL,
                http_client=httpx.AsyncClient(verify=settings.LOCAL_OPENAI_VERIFY_SSL)
            )
            self.embedding_model = settings.LOCAL_EMBEDDING_MODEL
            self.chat_model = settings.LOCAL_CHAT_MODEL
            self.service_type = "Local OpenAI"
            logger.info(f"Using locally hosted OpenAI service at {settings.LOCAL_OPENAI_BASE_URL}")

        else:
            # Standard OpenAI service
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            self.embedding_model = settings.EMBEDDING_MODEL or "text-embedding-3-small"
            self.chat_model = settings.CHAT_MODEL or "gpt-4o-mini"
            self.service_type = "OpenAI"
            logger.info("Using standard OpenAI service")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_embeddings(self, texts: Union[str, List[str]]) -> List[List[float]]:
        """Generate embeddings for text(s) using OpenAI API"""
        try:
            if isinstance(texts, str):
                texts = [texts]

            # Process in batches to avoid rate limits
            batch_size = 100  # OpenAI allows up to 2048 inputs per request
            all_embeddings = []

            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]

                response = await self.client.embeddings.create(
                    input=batch,
                    model=self.embedding_model,
                    encoding_format="float"
                )

                batch_embeddings = [data.embedding for data in response.data]
                all_embeddings.extend(batch_embeddings)

                # Small delay between batches to respect rate limits
                if i + batch_size < len(texts):
                    await asyncio.sleep(0.1)

            logger.info(f"Generated embeddings for {len(texts)} texts using {self.embedding_model}")
            return all_embeddings

        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            raise

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_answer(self, query: str, context_chunks: List[str]) -> tuple[str, int]:
        """Generate answer based on context chunks using OpenAI Chat API"""
        try:
            # Format context for the prompt
            context = "\n\n".join([f"CHUNK {i + 1}:\n{chunk}" for i, chunk in enumerate(context_chunks)])

            system_prompt = """You are an AI assistant that answers questions based solely on the provided document context. 
Follow these rules strictly:

1. ONLY use information from the provided context chunks
2. If the answer cannot be found in the context, respond with "I cannot find this information in the provided documents"
3. Be specific and cite which chunk the information comes from when possible
4. Provide direct, accurate answers without speculation
5. If multiple chunks contain relevant information, synthesize them coherently
6. Keep your response concise but comprehensive"""

            user_prompt = f"""CONTEXT CHUNKS:
{context}

QUESTION: {query}

Please provide a detailed answer based only on the information in the context chunks above."""

            response = await self.client.chat.completions.create(
                model=self.chat_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1,
                max_tokens=1000,
                top_p=1.0,
                frequency_penalty=0.0,
                presence_penalty=0.0
            )

            answer = response.choices[0].message.content
            tokens_used = response.usage.total_tokens

            logger.info(f"Generated answer using {tokens_used} tokens with {self.chat_model}")
            return answer, tokens_used

        except Exception as e:
            logger.error(f"Error generating answer: {e}")
            raise

    async def get_embedding_dimension(self) -> int:
        """Get the dimension of embeddings for the current model"""
        if settings.USE_AZURE_OPENAI:
            # Azure OpenAI model dimensions
            model_dimensions = {
                "text-embedding-ada-002": 1536,
                "text-embedding-3-small": 1536,
                "text-embedding-3-large": 3072
            }
            return model_dimensions.get(settings.AZURE_EMBEDDING_MODEL_NAME, 1536)

        elif settings.USE_LOCAL_OPENAI:
            # Local OpenAI model dimensions - may vary based on your setup
            model_dimensions = {
                "text-embedding-ada-002": 1536,
                "text-embedding-3-small": 1536,
                "text-embedding-3-large": 3072,
                "all-MiniLM-L6-v2": 384,  # Common local embedding model
                "all-mpnet-base-v2": 768,  # Another common local model
                "custom-embedding": settings.LOCAL_EMBEDDING_DIMENSION or 1536
            }
            return model_dimensions.get(settings.LOCAL_EMBEDDING_MODEL, settings.LOCAL_EMBEDDING_DIMENSION or 1536)

        else:
            # Standard OpenAI model dimensions
            model_dimensions = {
                "text-embedding-3-small": 1536,
                "text-embedding-3-large": 3072,
                "text-embedding-ada-002": 1536
            }
            return model_dimensions.get(self.embedding_model, 1536)

    async def health_check(self) -> dict:
        """Check if OpenAI service is accessible"""
        try:
            # Test with a simple embedding request
            test_response = await self.client.embeddings.create(
                input="test",
                model=self.embedding_model
            )

            return {
                "status": "healthy",
                "service_type": self.service_type,
                "embedding_model": self.embedding_model,
                "chat_model": self.chat_model,
                "embedding_dimension": len(test_response.data[0].embedding),
                "endpoint": self._get_endpoint_info()
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e)
            }

    def _get_endpoint_info(self) -> dict:
        """Get endpoint information based on service type"""
        if settings.USE_AZURE_OPENAI:
            return {
                "type": "azure",
                "endpoint": settings.AZURE_OPENAI_ENDPOINT,
                "api_version": settings.AZURE_OPENAI_API_VERSION
            }
        elif settings.USE_LOCAL_OPENAI:
            return {
                "type": "local",
                "base_url": settings.LOCAL_OPENAI_BASE_URL,
                "verify_ssl": settings.LOCAL_OPENAI_VERIFY_SSL
            }
        else:
            return {
                "type": "openai",
                "endpoint": "https://api.openai.com"
            }


# Global instance
openai_service = OpenAIService()