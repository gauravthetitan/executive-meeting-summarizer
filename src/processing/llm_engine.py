"""LLM engine — async client around a local Ollama server.

This module provides `OllamaEngine`, a small asynchronous wrapper around
the Ollama HTTP API. It supports synchronous generation and a streaming
generator for token-by-token output.

The implementation is intentionally minimal for Phase 1 and focuses on
robust HTTP handling and clear exceptions when the Ollama service is
unavailable.
"""

from __future__ import annotations

import aiohttp
import asyncio
import json
from typing import Optional, AsyncGenerator


class OllamaEngine:
	"""Async client for the Ollama API.

	Example:
		engine = await OllamaEngine.create(model="llama3", base_url="http://localhost:11434")
		text = await engine.generate("Hello")
		await engine.close()
	"""

	def __init__(self, base_url: str, model: str):
		self.base_url: str = base_url
		self.model: str = model
		self.session: Optional[aiohttp.ClientSession] = None

	@classmethod
	async def create(cls, model: str = "gemma4", base_url: str = "http://localhost:11434") -> "OllamaEngine":
		"""Factory: create an instance and open an aiohttp session.

		Performs a lightweight health check against `GET /api/tags` and
		raises a :class:`ConnectionError` if the service is unreachable.
		"""
		instance = cls(base_url, model)
		instance.session = aiohttp.ClientSession()
		await instance._check_health()
		return instance

	async def _check_health(self) -> None:
		"""Check that Ollama is reachable by calling `GET /api/tags`.

		Raises:
			ConnectionError: when the Ollama service cannot be reached
							  or returns a non-200 status code.
		"""
		if not self.session:
			raise ConnectionError("HTTP session is not initialized")
		try:
			async with self.session.get(f"{self.base_url}/api/tags") as resp:
				if resp.status != 200:
					raise ConnectionError(f"Ollama returned status {resp.status}")
		except aiohttp.ClientError as e:
			raise ConnectionError(f"Cannot connect to Ollama at {self.base_url}: {e}")

	async def generate(self, prompt: str, temperature: float = 0.7, max_tokens: int = 2000) -> str:
		"""Send a prompt to Ollama and return the full response as text.

		Uses `POST /api/generate` with `stream=False`.

		Args:
			prompt: the text prompt to send to the model.
			temperature: sampling temperature.
			max_tokens: maximum number of tokens to generate.

		Returns:
			The generated response text (empty string if none).

		Raises:
			RuntimeError: when Ollama returns a non-200 status code.
		"""
		if not self.session:
			raise RuntimeError("HTTP session is not initialized")

		payload = {
			"model": self.model,
			"prompt": prompt,
			"temperature": temperature,
			"max_tokens": max_tokens,
			"stream": False,
		}

		url = f"{self.base_url}/api/generate"
		try:
			async with self.session.post(url, json=payload) as resp:
				if resp.status != 200:
					error_text = await resp.text()
					raise RuntimeError(f"Ollama error {resp.status}: {error_text}")
				data = await resp.json()
				return data.get("response", "")
		except aiohttp.ClientError as e:
			raise ConnectionError(f"Connection error when calling Ollama: {e}")

	async def stream_generate(self, prompt: str, temperature: float = 0.7) -> AsyncGenerator[str, None]:
		"""Stream response pieces from Ollama token-by-token.

		This yields partial response strings as they arrive. The exact
		JSON structure returned by Ollama may vary; we try to decode each
		line as JSON and yield the `response` field when present.
		"""
		if not self.session:
			raise RuntimeError("HTTP session is not initialized")

		payload = {
			"model": self.model,
			"prompt": prompt,
			"temperature": temperature,
			"stream": True,
		}

		url = f"{self.base_url}/api/generate"
		try:
			async with self.session.post(url, json=payload) as resp:
				if resp.status != 200:
					text = await resp.text()
					raise RuntimeError(f"Ollama error {resp.status}: {text}")

				async for chunk in resp.content:
					if not chunk:
						continue
					try:
						text = chunk.decode("utf-8").strip()
					except Exception:
						continue
					if not text:
						continue
					# Ollama may emit several JSON objects; handle safely
					for line in text.splitlines():
						line = line.strip()
						if not line:
							continue
						try:
							data = json.loads(line)
						except json.JSONDecodeError:
							continue
						resp_part = data.get("response") or data.get("token") or ""
						if resp_part:
							yield resp_part
		except aiohttp.ClientError as e:
			raise ConnectionError(f"Connection error when streaming from Ollama: {e}")

	async def close(self) -> None:
		"""Close the underlying HTTP session."""
		if self.session:
			await self.session.close()
			self.session = None

