"""Shared AI transport — supports Ollama (local) and Groq (cloud).

Provider selection via environment:
  - GROQ_API_KEY set  → Groq API (llama-3.1-8b-instant, OpenAI-compatible)
  - else              → Ollama local (original behaviour)

Groq's /openai/v1/chat/completions endpoint is OpenAI-compatible, so the
same message format works without changing any caller.
"""
import asyncio, json
import httpx
from fastapi import HTTPException
from .config import settings

_gate = asyncio.Semaphore(1)


async def _generate_ollama(messages: list, schema=None) -> str:
    """Call the local Ollama HTTP server."""
    if schema:
        example = {
            'correctness': 3, 'clarity': 3, 'depth': 3,
            'feedback': 'Specific constructive feedback.',
            'next_question': 'One relevant follow-up question?',
        }
        messages = [
            *messages,
            {
                'role': 'user',
                'content': (
                    'Evaluate the candidate answer above. Return JSON using exactly these keys '
                    'and value types, with your own values: ' + json.dumps(example) +
                    '. Scores are integers from 0 to 5. No markdown.'
                ),
            },
        ]
    async with httpx.AsyncClient(timeout=180) as client:
        async with _gate:
            response = await client.post(
                settings.ollama_url + '/api/chat',
                json={
                    'model': settings.ollama_model,
                    'messages': messages,
                    'stream': False,
                    'format': 'json' if schema else '',
                    'options': {
                        'temperature': 0.3,
                        'num_ctx': settings.ollama_context,
                        'num_predict': settings.ollama_predict,
                    },
                },
            )
        response.raise_for_status()
        text = response.json()['message']['content'].strip()
        if not text:
            raise ValueError('Empty response')
        return text


async def _generate_groq(messages: list, schema=None) -> str:
    """Call the Groq OpenAI-compatible endpoint."""
    if schema:
        example = {
            'correctness': 3, 'clarity': 3, 'depth': 3,
            'feedback': 'Specific constructive feedback.',
            'next_question': 'One relevant follow-up question?',
        }
        messages = [
            *messages,
            {
                'role': 'user',
                'content': (
                    'Evaluate the candidate answer above. Return JSON using exactly these keys '
                    'and value types, with your own values: ' + json.dumps(example) +
                    '. Scores are integers from 0 to 5. No markdown, no code fences.'
                ),
            },
        ]
        response_format = {'type': 'json_object'}
    else:
        response_format = None

    headers = {
        'Authorization': f'Bearer {settings.groq_api_key.strip()}',
        'Content-Type': 'application/json',
        'User-Agent': 'PlacementStudio/1.0',
    }
    payload: dict = {
        'model': settings.groq_model.strip(),
        'messages': messages,
        'temperature': 0.3,
        'max_tokens': settings.ollama_predict,
    }
    if response_format:
        payload['response_format'] = response_format

    async with httpx.AsyncClient(timeout=120) as client:
        async with _gate:
            response = await client.post(
                'https://api.groq.com/openai/v1/chat/completions',
                headers=headers,
                json=payload,
            )
        if response.status_code >= 400:
            raise HTTPException(
                503,
                f'Groq API error ({response.status_code}): {response.text[:300]}',
            )
        text = response.json()['choices'][0]['message']['content'].strip()
        if not text:
            raise ValueError('Empty response')
        return text


async def generate(messages: list, schema=None) -> str:
    """Generate a response from whichever provider is configured."""
    try:
        if settings.groq_api_key.strip():
            return await _generate_groq(messages, schema)
        return await _generate_ollama(messages, schema)
    except HTTPException:
        raise
    except (httpx.HTTPError, KeyError, ValueError) as exc:
        raise HTTPException(
            503,
            'AI could not answer. '
            + (f'Check your GROQ_API_KEY and model quota ({type(exc).__name__}).'
               if settings.groq_api_key.strip()
               else 'Check that Ollama is running and the configured model is installed.')
            + ' Your last saved answer is unchanged.',
        )
