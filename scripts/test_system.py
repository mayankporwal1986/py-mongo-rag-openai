"""
System test script to verify the complete pipeline
"""

import asyncio
import aiohttp
import json


async def test_complete_pipeline():
    """Test the complete document processing pipeline"""

    base_url = "http://localhost:8000/api/v1"

    # Test 1: Health check
    print("1. Testing health check...")
    async with aiohttp.ClientSession() as session:
        async with session.get("http://localhost:8000/health") as response:
            print(f"Health check: {response.status}")
            health_data = await response.json()
            print(f"Response: {health_data}")

    # Test 2: Document upload
    print("\n2. Testing document upload...")
    test_content = "This is a test document with multiple sentences. It contains information about artificial intelligence and machine learning. The document discusses various algorithms and their applications in real-world scenarios."

    # Create a test file
    with open("test_document.txt", "w") as f:
        f.write(test_content)

    async with aiohttp.ClientSession() as session:
        with open("test_document.txt", "rb") as f:
            data = aiohttp.FormData()
            data.add_field('file', f, filename='test_document.txt', content_type='text/plain')

            async with session.post(f"{base_url}/upload", data=data) as response:
                print(f"Upload status: {response.status}")
                if response.status == 200:
                    upload_result = await response.json()
                    print(f"Document ID: {upload_result.get('documentId')}")
                else:
                    error_text = await response.text()
                    print(f"Upload error: {error_text}")

    # Wait a moment for processing
    await asyncio.sleep(2)

    # Test 3: Search and answer
    print("\n3. Testing search and answer...")
    search_data = {
        "query": "What does the document say about artificial intelligence?",
        "limit": 3
    }

    async with aiohttp.ClientSession() as session:
        async with session.post(
                f"{base_url}/search",
                json=search_data,
                headers={"Content-Type": "application/json"}
        ) as response:
            print(f"Search status: {response.status}")
            if response.status == 200:
                search_result = await response.json()
                print(f"Answer: {search_result.get('answer')}")
                print(f"Sources found: {len(search_result.get('sources', []))}")
            else:
                error_text = await response.text()
                print(f"Search error: {error_text}")

    # Test 4: List documents
    print("\n4. Testing document listing...")
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{base_url}/documents") as response:
            print(f"List documents status: {response.status}")
            if response.status == 200:
                docs_result = await response.json()
                print(f"Total documents: {docs_result.get('totalDocuments')}")

    # Clean up
    import os
    if os.path.exists("test_document.txt"):
        os.remove("test_document.txt")


if __name__ == "__main__":
    asyncio.run(test_complete_pipeline())