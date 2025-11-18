"""LLM client for AI-powered extraction."""
import json
import logging
from typing import Dict, Any, Optional
from anthropic import Anthropic
from openai import OpenAI
import google.generativeai as genai
from config import settings
from ai.prompts import EXTRACTION_SYSTEM_PROMPT, EXTRACTION_USER_PROMPT

logger = logging.getLogger(__name__)


class LLMClient:
    """Client for interacting with LLM APIs."""

    def __init__(self):
        """Initialize the LLM client based on configuration."""
        self.provider = settings.ai_provider.lower()
        self.model = settings.ai_model

        if self.provider == "anthropic":
            if not settings.anthropic_api_key:
                raise ValueError("ANTHROPIC_API_KEY is required when using Anthropic provider")
            self.client = Anthropic(api_key=settings.anthropic_api_key)
        elif self.provider == "openai":
            if not settings.openai_api_key:
                raise ValueError("OPENAI_API_KEY is required when using OpenAI provider")
            self.client = OpenAI(api_key=settings.openai_api_key)
        elif self.provider == "gemini":
            if not settings.google_api_key:
                raise ValueError("GOOGLE_API_KEY is required when using Gemini provider")
            genai.configure(api_key=settings.google_api_key)
            self.client = genai.GenerativeModel(self.model)
        else:
            raise ValueError(f"Unsupported AI provider: {self.provider}")

        logger.info(f"Initialized LLM client with provider: {self.provider}, model: {self.model}")

    def extract_program_info(
        self,
        html_content: str,
        program_url: str,
        platform: str = "Unknown"
    ) -> Dict[str, Any]:
        """
        Extract bug bounty program information from HTML content.

        Args:
            html_content: The HTML content to analyze
            program_url: The URL of the program
            platform: The platform name (e.g., HackerOne)

        Returns:
            Extracted program information as a dictionary
        """
        # Truncate HTML if too large (keep first 100k chars)
        if len(html_content) > 100000:
            logger.warning("HTML content too large, truncating to 100k characters")
            html_content = html_content[:100000] + "\n... [truncated]"

        user_prompt = EXTRACTION_USER_PROMPT.format(
            program_url=program_url,
            platform=platform,
            html_content=html_content
        )

        try:
            if self.provider == "anthropic":
                response = self._extract_with_anthropic(user_prompt)
            elif self.provider == "openai":
                response = self._extract_with_openai(user_prompt)
            elif self.provider == "gemini":
                response = self._extract_with_gemini(user_prompt)
            else:
                raise ValueError(f"Unsupported provider: {self.provider}")

            # Parse JSON response
            result = self._parse_json_response(response)
            logger.info(f"Successfully extracted program info for: {program_url}")
            return result

        except Exception as e:
            logger.error(f"Error during extraction: {e}")
            raise

    def _extract_with_anthropic(self, user_prompt: str) -> str:
        """Extract using Anthropic's Claude API."""
        logger.debug("Calling Anthropic API...")

        message = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            system=EXTRACTION_SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": user_prompt
                }
            ]
        )

        response_text = message.content[0].text
        logger.debug(f"Received response from Anthropic ({len(response_text)} chars)")
        return response_text

    def _extract_with_openai(self, user_prompt: str) -> str:
        """Extract using OpenAI's GPT API."""
        logger.debug("Calling OpenAI API...")

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": EXTRACTION_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"},
            max_tokens=4096
        )

        response_text = response.choices[0].message.content
        logger.debug(f"Received response from OpenAI ({len(response_text)} chars)")
        return response_text

    def _extract_with_gemini(self, user_prompt: str) -> str:
        """Extract using Google's Gemini API."""
        logger.debug("Calling Gemini API...")

        # Combine system and user prompts for Gemini
        full_prompt = f"{EXTRACTION_SYSTEM_PROMPT}\n\n{user_prompt}"

        # Configure generation settings
        generation_config = {
            "temperature": 0.1,
            "top_p": 0.95,
            "top_k": 40,
            "max_output_tokens": 4096,
        }

        response = self.client.generate_content(
            full_prompt,
            generation_config=generation_config
        )

        response_text = response.text
        logger.debug(f"Received response from Gemini ({len(response_text)} chars)")
        return response_text

    def _parse_json_response(self, response: str) -> Dict[str, Any]:
        """
        Parse JSON from LLM response.

        Handles cases where the response might include markdown code blocks or extra text.
        """
        # Try to extract JSON from markdown code blocks
        if "```json" in response:
            start = response.find("```json") + 7
            end = response.find("```", start)
            json_str = response[start:end].strip()
        elif "```" in response:
            start = response.find("```") + 3
            end = response.find("```", start)
            json_str = response[start:end].strip()
        else:
            json_str = response.strip()

        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.debug(f"Response was: {response[:500]}...")
            raise ValueError(f"Invalid JSON response from LLM: {e}")

    def validate_extraction(
        self,
        extracted_data: Dict[str, Any],
        html_excerpt: str
    ) -> Dict[str, Any]:
        """
        Validate and potentially correct extracted data.

        Args:
            extracted_data: The initially extracted data
            html_excerpt: A relevant excerpt from the original HTML

        Returns:
            Validated/corrected data
        """
        from ai.prompts import VALIDATION_PROMPT

        validation_prompt = VALIDATION_PROMPT.format(
            extracted_data=json.dumps(extracted_data, indent=2),
            html_excerpt=html_excerpt[:5000]  # Limit excerpt size
        )

        try:
            if self.provider == "anthropic":
                response = self._extract_with_anthropic(validation_prompt)
            elif self.provider == "openai":
                response = self._extract_with_openai(validation_prompt)
            elif self.provider == "gemini":
                response = self._extract_with_gemini(validation_prompt)
            else:
                raise ValueError(f"Unsupported provider: {self.provider}")

            validated_data = self._parse_json_response(response)
            logger.info("Data validation completed")
            return validated_data

        except Exception as e:
            logger.warning(f"Validation failed, returning original data: {e}")
            return extracted_data
