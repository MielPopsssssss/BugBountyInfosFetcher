"""HackerOne platform handler."""
import logging
from typing import List, Dict, Any
from platforms.base import BasePlatform
from models.program import BugBountyProgram, Asset, VulnerabilityType, RewardRange, ContactInfo
from extractors.web_fetcher import WebFetcher
from ai.llm_client import LLMClient
from pydantic import ValidationError

logger = logging.getLogger(__name__)


class HackerOnePlatform(BasePlatform):
    """Handler for HackerOne bug bounty programs."""

    def __init__(self):
        """Initialize HackerOne platform handler."""
        super().__init__()
        self.platform_name = "HackerOne"
        self.base_url = "https://hackerone.com"
        self.fetcher = WebFetcher()
        self.llm_client = LLMClient()

    def get_program_urls(self, program_identifier: str) -> List[str]:
        """
        Get URLs to fetch for a HackerOne program.

        Args:
            program_identifier: Program name or full URL

        Returns:
            List of URLs to fetch
        """
        program_name = self.normalize_program_identifier(program_identifier)

        urls = [
            f"{self.base_url}/{program_name}",
            f"{self.base_url}/{program_name}/policy_scopes"
        ]

        logger.info(f"Generated URLs for program '{program_name}': {urls}")
        return urls

    def extract_program(self, program_identifier: str) -> BugBountyProgram:
        """
        Extract bug bounty program information from HackerOne.

        Args:
            program_identifier: Program name or URL

        Returns:
            BugBountyProgram object with extracted information
        """
        program_name = self.normalize_program_identifier(program_identifier)
        urls = self.get_program_urls(program_name)

        # Fetch all relevant pages
        html_contents = []
        for url in urls:
            html = self.fetcher.fetch_url(url)
            if html:
                # Clean HTML for better AI processing
                cleaned = self.fetcher.clean_html(html)
                html_contents.append(cleaned)
            else:
                logger.warning(f"Failed to fetch {url}")

        if not html_contents:
            raise ValueError(f"Could not fetch any content for program: {program_name}")

        # Combine HTML content
        combined_html = "\n\n<!-- PAGE SEPARATOR -->\n\n".join(html_contents)

        # Use AI to extract structured information
        logger.info("Extracting program information using AI...")
        extracted_data = self.llm_client.extract_program_info(
            html_content=combined_html,
            program_url=urls[0],
            platform=self.platform_name
        )

        # Convert to BugBountyProgram model
        program = self._convert_to_program_model(extracted_data, urls[0])

        logger.info(f"Successfully extracted program: {program.program_name}")
        return program

    def _convert_to_program_model(
        self,
        data: Dict[str, Any],
        program_url: str
    ) -> BugBountyProgram:
        """
        Convert extracted data dictionary to BugBountyProgram model.

        Args:
            data: Extracted data from LLM
            program_url: Main program URL

        Returns:
            BugBountyProgram object
        """
        try:
            # Convert nested objects to proper models
            in_scope = [Asset(**asset) for asset in data.get("in_scope_assets", [])]
            out_scope = [Asset(**asset) for asset in data.get("out_of_scope_assets", [])]
            allowed_vulns = [VulnerabilityType(**v) for v in data.get("allowed_vulnerabilities", [])]
            disallowed_vulns = [VulnerabilityType(**v) for v in data.get("disallowed_vulnerabilities", [])]
            rewards = [RewardRange(**r) for r in data.get("rewards", [])]

            # Handle contact info
            contact_data = data.get("contact_info")
            contact = ContactInfo(**contact_data) if contact_data else None

            # Create program object
            program = BugBountyProgram(
                program_name=data.get("program_name", "Unknown"),
                platform=data.get("platform", self.platform_name),
                program_url=data.get("program_url", program_url),
                company_name=data.get("company_name"),
                program_type=data.get("program_type"),
                managed_by=data.get("managed_by"),
                in_scope_assets=in_scope,
                out_of_scope_assets=out_scope,
                allowed_vulnerabilities=allowed_vulns,
                disallowed_vulnerabilities=disallowed_vulns,
                rewards=rewards,
                offers_bounties=data.get("offers_bounties", True),
                rules=data.get("rules", []),
                guidelines=data.get("guidelines", []),
                safe_harbor=data.get("safe_harbor"),
                disclosure_policy=data.get("disclosure_policy"),
                contact_info=contact,
                raw_data=data
            )

            return program

        except ValidationError as e:
            logger.error(f"Validation error creating BugBountyProgram: {e}")
            raise
        except Exception as e:
            logger.error(f"Error converting data to model: {e}")
            raise

    def validate_program_data(self, data: Dict[str, Any]) -> bool:
        """
        Validate extracted HackerOne program data.

        Args:
            data: Extracted program data

        Returns:
            True if valid, False otherwise
        """
        required_fields = ["program_name", "platform", "program_url"]

        for field in required_fields:
            if field not in data or not data[field]:
                logger.error(f"Missing required field: {field}")
                return False

        return True

    def normalize_program_identifier(self, identifier: str) -> str:
        """
        Normalize HackerOne program identifier.

        Args:
            identifier: Program name or URL

        Returns:
            Normalized program name
        """
        # Remove protocol and domain if full URL provided
        if "hackerone.com/" in identifier:
            parts = identifier.split("hackerone.com/")[-1]
            # Remove any path components after program name
            program_name = parts.split("/")[0]
            return program_name.strip()

        return identifier.strip()
