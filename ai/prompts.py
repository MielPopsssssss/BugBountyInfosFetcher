"""Prompt templates for AI-powered extraction."""

EXTRACTION_SYSTEM_PROMPT = """You are an expert at extracting structured information from bug bounty program pages.
Your task is to carefully analyze the provided HTML content and extract all relevant information about the bug bounty program.

Focus on extracting:
1. Program identification (name, company, platform)
2. In-scope assets (domains, subdomains, IP ranges, applications, APIs, mobile apps)
3. Out-of-scope assets
4. Allowed vulnerability types and attack methods
5. Disallowed vulnerability types and attack methods
6. Reward structure and bounty amounts
7. Program rules and guidelines
8. Response times and metrics
9. Disclosure policy
10. Contact information

Be thorough and precise. If information is not clearly stated, use null/empty values rather than guessing."""

EXTRACTION_USER_PROMPT = """Please extract all bug bounty program information from the following HTML content.

Program URL: {program_url}
Platform: {platform}

HTML Content:
---
{html_content}
---

Extract the information and return it in the following JSON schema:

{{
  "program_name": "string",
  "platform": "string",
  "program_url": "string",
  "company_name": "string or null",
  "program_type": "string (public/private/invite-only) or null",
  "managed_by": "string or null",
  "in_scope_assets": [
    {{
      "type": "string (domain/subdomain/ip/application/api/mobile/other)",
      "value": "string",
      "description": "string or null",
      "eligible_for_bounty": boolean
    }}
  ],
  "out_of_scope_assets": [
    {{
      "type": "string",
      "value": "string",
      "description": "string or null",
      "eligible_for_bounty": boolean
    }}
  ],
  "allowed_vulnerabilities": [
    {{
      "name": "string",
      "allowed": true,
      "notes": "string or null"
    }}
  ],
  "disallowed_vulnerabilities": [
    {{
      "name": "string",
      "allowed": false,
      "notes": "string or null"
    }}
  ],
  "rewards": [
    {{
      "severity": "string (critical/high/medium/low)",
      "min_amount": number or null,
      "max_amount": number or null,
      "currency": "string"
    }}
  ],
  "offers_bounties": boolean,
  "rules": ["string"],
  "guidelines": ["string"],
  "safe_harbor": "string or null",
  "disclosure_policy": "string or null",
  "contact_info": {{
    "email": "string or null",
    "security_page": "string or null",
    "preferred_languages": ["string"]
  }}
}}

Return ONLY valid JSON. Do not include any explanatory text before or after the JSON."""

VALIDATION_PROMPT = """Review the following extracted bug bounty program data and validate its completeness and accuracy.

Extracted Data:
{extracted_data}

Original HTML (excerpt):
{html_excerpt}

Please verify:
1. All URLs are properly formatted
2. Asset scopes are clearly defined
3. Vulnerability types are correctly categorized
4. Reward amounts are properly extracted
5. No critical information is missing

If you find any errors or omissions, provide a corrected version of the data.
Return the validated/corrected data in the same JSON format."""
