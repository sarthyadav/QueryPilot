import httpx

from app.core.config import (
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OLLAMA_TIMEOUT,
    OLLAMA_TEMPERATURE,
    OLLAMA_MAX_TOKENS,
    OLLAMA_CONTEXT_WINDOW
)


class OllamaClientError(Exception):
    pass


def generate_text(
    prompt: str,
    system_prompt: str | None = None,
    *,
    transport: httpx.BaseTransport | None = None
) -> str:

    if not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": OLLAMA_TEMPERATURE,
            "num_predict": OLLAMA_MAX_TOKENS,
            "num_ctx": OLLAMA_CONTEXT_WINDOW
        }
    }

    if system_prompt:
        payload["system"] = system_prompt

    try:

        with httpx.Client(
            timeout=httpx.Timeout(
                OLLAMA_TIMEOUT,
                connect=5.0
            ),
            transport=transport,
            trust_env=False,
            follow_redirects=False
        ) as client:

            response = client.post(
                f"{OLLAMA_BASE_URL}/api/generate",
                json=payload
            )

            response.raise_for_status()

    except httpx.TimeoutException as exc:

        raise OllamaClientError(
            "Ollama took too long to respond."
        ) from exc

    except httpx.HTTPStatusError as exc:

        raise OllamaClientError(
            f"Ollama returned HTTP status "
            f"{exc.response.status_code}."
        ) from exc

    except httpx.RequestError as exc:

        raise OllamaClientError(
            "Unable to communicate with Ollama."
        ) from exc

    try:

        data = response.json()

    except ValueError as exc:

        raise OllamaClientError(
            "Ollama returned invalid JSON."
        ) from exc

    if not isinstance(data, dict):
        raise OllamaClientError(
            "Unexpected Ollama response format."
        )

    generated_text = data.get("response")

    if (
        not isinstance(generated_text, str)
        or not generated_text.strip()
    ):
        raise OllamaClientError(
            "Ollama returned an empty or invalid response."
        )

    return generated_text.strip()


if __name__ == "__main__":

    try:

        answer = generate_text(
            "Explain SQL in one sentence."
        )

        print("Ollama response:")
        print(answer)

    except OllamaClientError as exc:

        raise SystemExit(str(exc))