"""Data models for bug bounty programs."""
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, HttpUrl, Field


class Asset(BaseModel):
    """Represents an in-scope or out-of-scope asset."""
    type: str = Field(..., description="Type of asset (domain, subdomain, ip, application, etc.)")
    value: str = Field(..., description="The asset identifier (e.g., *.example.com)")
    description: Optional[str] = Field(None, description="Additional details about the asset")
    eligible_for_bounty: bool = Field(True, description="Whether this asset is eligible for rewards")


class VulnerabilityType(BaseModel):
    """Represents an allowed or disallowed vulnerability/attack type."""
    name: str = Field(..., description="Vulnerability type (e.g., XSS, SQL Injection)")
    allowed: bool = Field(..., description="Whether this attack is allowed")
    notes: Optional[str] = Field(None, description="Additional context or restrictions")


class RewardRange(BaseModel):
    """Represents reward ranges for different severity levels."""
    severity: str = Field(..., description="Severity level (critical, high, medium, low)")
    min_amount: Optional[float] = Field(None, description="Minimum reward amount")
    max_amount: Optional[float] = Field(None, description="Maximum reward amount")
    currency: str = Field("USD", description="Currency code")


class ContactInfo(BaseModel):
    """Contact information for the program."""
    email: Optional[str] = None
    security_page: Optional[HttpUrl] = None
    preferred_languages: List[str] = Field(default_factory=list)


class BugBountyProgram(BaseModel):
    """Complete bug bounty program information."""

    # Basic Information
    program_name: str = Field(..., description="Name of the bug bounty program")
    platform: str = Field(..., description="Platform hosting the program (e.g., HackerOne)")
    program_url: HttpUrl = Field(..., description="URL to the program page")
    company_name: Optional[str] = Field(None, description="Company offering the program")

    # Program Details
    program_type: Optional[str] = Field(None, description="Type: public, private, invite-only")
    managed_by: Optional[str] = Field(None, description="Who manages the program")

    # Scope
    in_scope_assets: List[Asset] = Field(default_factory=list, description="Assets in scope")
    out_of_scope_assets: List[Asset] = Field(default_factory=list, description="Assets out of scope")

    # Vulnerabilities
    allowed_vulnerabilities: List[VulnerabilityType] = Field(
        default_factory=list,
        description="Allowed vulnerability types"
    )
    disallowed_vulnerabilities: List[VulnerabilityType] = Field(
        default_factory=list,
        description="Disallowed vulnerability types"
    )

    # Rewards
    rewards: List[RewardRange] = Field(default_factory=list, description="Reward structure")
    offers_bounties: bool = Field(True, description="Whether the program offers monetary rewards")

    # Additional Details
    response_efficiency: Optional[Dict[str, Any]] = Field(
        None,
        description="Response time metrics"
    )
    safe_harbor: Optional[str] = Field(None, description="Safe harbor policy details")
    disclosure_policy: Optional[str] = Field(None, description="Disclosure policy")

    # Rules and Guidelines
    rules: List[str] = Field(default_factory=list, description="Program rules")
    guidelines: List[str] = Field(default_factory=list, description="Submission guidelines")

    # Contact
    contact_info: Optional[ContactInfo] = None

    # Metadata
    extracted_at: datetime = Field(default_factory=datetime.now)
    raw_data: Optional[Dict[str, Any]] = Field(None, description="Raw extracted data for reference")

    class Config:
        json_schema_extra = {
            "example": {
                "program_name": "Example Security",
                "platform": "HackerOne",
                "program_url": "https://hackerone.com/example",
                "company_name": "Example Corp",
                "program_type": "public",
                "in_scope_assets": [
                    {
                        "type": "domain",
                        "value": "*.example.com",
                        "description": "All subdomains",
                        "eligible_for_bounty": True
                    }
                ],
                "offers_bounties": True
            }
        }
