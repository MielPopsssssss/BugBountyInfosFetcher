"""Template rendering for bug bounty program data."""
import logging
from pathlib import Path
from typing import Optional
from jinja2 import Environment, FileSystemLoader, Template
from models.program import BugBountyProgram
from config import settings

logger = logging.getLogger(__name__)


class TemplateRenderer:
    """Renders bug bounty program data using Jinja2 templates."""

    def __init__(self, template_dir: Optional[Path] = None):
        """
        Initialize the template renderer.

        Args:
            template_dir: Directory containing templates (defaults to settings.template_dir)
        """
        self.template_dir = template_dir or settings.template_dir
        self.template_dir.mkdir(parents=True, exist_ok=True)

        self.env = Environment(
            loader=FileSystemLoader(str(self.template_dir)),
            autoescape=False,  # We're generating jinja templates, not HTML
            trim_blocks=True,
            lstrip_blocks=True
        )

        # Add custom filters
        self.env.filters['format_currency'] = self._format_currency

        logger.info(f"Template renderer initialized with directory: {self.template_dir}")

    def render_program(
        self,
        program: BugBountyProgram,
        template_name: Optional[str] = None,
        output_path: Optional[Path] = None
    ) -> str:
        """
        Render a bug bounty program using a template.

        Args:
            program: BugBountyProgram object to render
            template_name: Name of template file to use
            output_path: Optional path to write output file

        Returns:
            Rendered template content
        """
        template_name = template_name or settings.default_template

        try:
            template = self.env.get_template(template_name)
        except Exception as e:
            logger.error(f"Failed to load template '{template_name}': {e}")
            logger.info("Falling back to default embedded template")
            template = self._get_default_template()

        # Render template
        rendered = template.render(program=program)

        # Write to file if output path specified
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(rendered, encoding='utf-8')
            logger.info(f"Rendered template written to: {output_path}")

        return rendered

    def _get_default_template(self) -> Template:
        """Get default embedded template if file not found."""
        default_template_content = """# Bug Bounty Program: {{ program.program_name }}

## Program Information
- **Program Name**: {{ program.program_name }}
- **Platform**: {{ program.platform }}
- **Company**: {{ program.company_name or 'N/A' }}
- **Program Type**: {{ program.program_type or 'N/A' }}
- **URL**: {{ program.program_url }}
- **Offers Bounties**: {{ 'Yes' if program.offers_bounties else 'No' }}

## In-Scope Assets
{% if program.in_scope_assets %}
{% for asset in program.in_scope_assets %}
- **{{ asset.type }}**: `{{ asset.value }}`
  {% if asset.description %}- Description: {{ asset.description }}{% endif %}
  - Eligible for Bounty: {{ 'Yes' if asset.eligible_for_bounty else 'No' }}
{% endfor %}
{% else %}
No in-scope assets defined.
{% endif %}

## Out-of-Scope Assets
{% if program.out_of_scope_assets %}
{% for asset in program.out_of_scope_assets %}
- **{{ asset.type }}**: `{{ asset.value }}`
  {% if asset.description %}- Description: {{ asset.description }}{% endif %}
{% endfor %}
{% else %}
No out-of-scope assets defined.
{% endif %}

## Allowed Vulnerabilities
{% if program.allowed_vulnerabilities %}
{% for vuln in program.allowed_vulnerabilities %}
- **{{ vuln.name }}**{% if vuln.notes %} - {{ vuln.notes }}{% endif %}
{% endfor %}
{% else %}
No specific vulnerabilities listed as allowed.
{% endif %}

## Disallowed Vulnerabilities
{% if program.disallowed_vulnerabilities %}
{% for vuln in program.disallowed_vulnerabilities %}
- **{{ vuln.name }}**{% if vuln.notes %} - {{ vuln.notes }}{% endif %}
{% endfor %}
{% else %}
No specific vulnerabilities listed as disallowed.
{% endif %}

## Rewards
{% if program.rewards %}
{% for reward in program.rewards %}
- **{{ reward.severity|title }}**: {{ reward.min_amount|format_currency(reward.currency) }} - {{ reward.max_amount|format_currency(reward.currency) }}
{% endfor %}
{% else %}
No reward information available.
{% endif %}

## Program Rules
{% if program.rules %}
{% for rule in program.rules %}
{{ loop.index }}. {{ rule }}
{% endfor %}
{% else %}
No specific rules listed.
{% endif %}

## Guidelines
{% if program.guidelines %}
{% for guideline in program.guidelines %}
- {{ guideline }}
{% endfor %}
{% else %}
No guidelines listed.
{% endif %}

## Policies

### Safe Harbor
{% if program.safe_harbor %}
{{ program.safe_harbor }}
{% else %}
No safe harbor information available.
{% endif %}

### Disclosure Policy
{% if program.disclosure_policy %}
{{ program.disclosure_policy }}
{% else %}
No disclosure policy information available.
{% endif %}

## Contact Information
{% if program.contact_info %}
- **Email**: {{ program.contact_info.email or 'N/A' }}
- **Security Page**: {{ program.contact_info.security_page or 'N/A' }}
- **Languages**: {{ program.contact_info.preferred_languages|join(', ') if program.contact_info.preferred_languages else 'N/A' }}
{% else %}
No contact information available.
{% endif %}

---
*Extracted on: {{ program.extracted_at.strftime('%Y-%m-%d %H:%M:%S') }}*
"""
        return Template(default_template_content)

    @staticmethod
    def _format_currency(value: Optional[float], currency: str = "USD") -> str:
        """
        Format currency value.

        Args:
            value: Numeric value
            currency: Currency code

        Returns:
            Formatted currency string
        """
        if value is None:
            return "N/A"

        currency_symbols = {
            "USD": "$",
            "EUR": "€",
            "GBP": "£",
        }

        symbol = currency_symbols.get(currency, currency + " ")
        return f"{symbol}{value:,.2f}"
