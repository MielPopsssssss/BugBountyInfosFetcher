"""Base class for platform handlers."""
from abc import ABC, abstractmethod
from typing import Dict, Any, List
from models.program import BugBountyProgram


class BasePlatform(ABC):
    """Abstract base class for bug bounty platform handlers."""

    def __init__(self):
        """Initialize the platform handler."""
        self.platform_name = "Unknown"

    @abstractmethod
    def extract_program(self, program_identifier: str) -> BugBountyProgram:
        """
        Extract bug bounty program information.

        Args:
            program_identifier: Program identifier (could be URL, program name, etc.)

        Returns:
            BugBountyProgram object with extracted information
        """
        pass

    @abstractmethod
    def get_program_urls(self, program_identifier: str) -> List[str]:
        """
        Get list of URLs to fetch for a program.

        Args:
            program_identifier: Program identifier

        Returns:
            List of URLs to fetch and analyze
        """
        pass

    def normalize_program_identifier(self, identifier: str) -> str:
        """
        Normalize program identifier.

        Args:
            identifier: Raw identifier (URL or program name)

        Returns:
            Normalized identifier
        """
        # Default implementation - can be overridden
        if identifier.startswith('http'):
            # Extract program name from URL
            parts = identifier.rstrip('/').split('/')
            return parts[-1]
        return identifier

    @abstractmethod
    def validate_program_data(self, data: Dict[str, Any]) -> bool:
        """
        Validate extracted program data.

        Args:
            data: Extracted program data

        Returns:
            True if data is valid, False otherwise
        """
        pass
