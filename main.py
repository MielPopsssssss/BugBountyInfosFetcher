#!/usr/bin/env python3
"""Bug Bounty Info Fetcher - Main CLI Entry Point."""
import logging
import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.logging import RichHandler
from rich.progress import Progress, SpinnerColumn, TextColumn

from config import settings
from platforms.hackerone import HackerOnePlatform
from templates.template_renderer import TemplateRenderer
from models.program import BugBountyProgram

# Initialize rich console for beautiful output
console = Console()


def setup_logging(verbose: bool = False):
    """Configure logging with rich handler."""
    level = logging.DEBUG if verbose else getattr(logging, settings.log_level)

    logging.basicConfig(
        level=level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(console=console, rich_tracebacks=True)]
    )


@click.group()
@click.option('-v', '--verbose', is_flag=True, help='Enable verbose logging')
@click.version_option(version='1.0.0')
def cli(verbose: bool):
    """Bug Bounty Info Fetcher - Extract bug bounty program information using AI."""
    setup_logging(verbose)


@cli.command()
@click.argument('program')
@click.option(
    '--platform',
    type=click.Choice(['hackerone', 'bugcrowd', 'intigriti'], case_sensitive=False),
    default='hackerone',
    help='Bug bounty platform'
)
@click.option(
    '--output',
    '-o',
    type=click.Path(),
    help='Output file path (default: output/<program_name>.jinja)'
)
@click.option(
    '--template',
    '-t',
    type=click.Path(exists=True),
    help='Custom Jinja2 template file'
)
@click.option(
    '--format',
    type=click.Choice(['jinja', 'json', 'yaml'], case_sensitive=False),
    default='jinja',
    help='Output format'
)
def extract(
    program: str,
    platform: str,
    output: Optional[str],
    template: Optional[str],
    format: str
):
    """
    Extract bug bounty program information.

    PROGRAM can be either a program name or full URL.

    Examples:

    \b
        bugbounty-fetcher extract security
        bugbounty-fetcher extract https://hackerone.com/security
        bugbounty-fetcher extract security --output my_program.jinja
        bugbounty-fetcher extract security --format json
    """
    try:
        console.print(f"\n[bold cyan]Bug Bounty Info Fetcher[/bold cyan]\n")
        console.print(f"[yellow]Platform:[/yellow] {platform.title()}")
        console.print(f"[yellow]Program:[/yellow] {program}\n")

        # Initialize platform handler
        if platform.lower() == 'hackerone':
            handler = HackerOnePlatform()
        else:
            console.print(f"[red]Error:[/red] Platform '{platform}' not yet implemented")
            sys.exit(1)

        # Extract program information with progress indicator
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Fetching program data...", total=None)

            try:
                bug_bounty_program = handler.extract_program(program)
                progress.update(task, description="[green]✓[/green] Extraction complete!")

            except Exception as e:
                progress.update(task, description="[red]✗[/red] Extraction failed!")
                console.print(f"\n[red]Error:[/red] {str(e)}")
                logging.exception("Extraction failed")
                sys.exit(1)

        # Display summary
        console.print(f"\n[bold green]Successfully extracted program:[/bold green] {bug_bounty_program.program_name}")
        console.print(f"[dim]Company:[/dim] {bug_bounty_program.company_name or 'N/A'}")
        console.print(f"[dim]In-Scope Assets:[/dim] {len(bug_bounty_program.in_scope_assets)}")
        console.print(f"[dim]Out-of-Scope Assets:[/dim] {len(bug_bounty_program.out_of_scope_assets)}")
        console.print(f"[dim]Reward Tiers:[/dim] {len(bug_bounty_program.rewards)}")

        # Generate output
        if format == 'json':
            output_content = bug_bounty_program.model_dump_json(indent=2)
            default_ext = 'json'
        elif format == 'yaml':
            try:
                import yaml
                output_content = yaml.dump(
                    bug_bounty_program.model_dump(),
                    default_flow_style=False,
                    sort_keys=False
                )
                default_ext = 'yaml'
            except ImportError:
                console.print("[yellow]Warning:[/yellow] PyYAML not installed, falling back to JSON")
                output_content = bug_bounty_program.model_dump_json(indent=2)
                default_ext = 'json'
        else:  # jinja
            renderer = TemplateRenderer()
            template_name = Path(template).name if template else None
            output_content = renderer.render_program(bug_bounty_program, template_name)
            default_ext = 'jinja'

        # Determine output path
        if not output:
            program_name = bug_bounty_program.program_name.replace(' ', '_').lower()
            output = settings.output_dir / f"{program_name}.{default_ext}"
        else:
            output = Path(output)

        # Write output file
        output = Path(output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(output_content, encoding='utf-8')

        console.print(f"\n[bold green]✓[/bold green] Output saved to: [cyan]{output}[/cyan]\n")

    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted by user[/yellow]")
        sys.exit(130)
    except Exception as e:
        console.print(f"\n[red]Unexpected error:[/red] {str(e)}")
        logging.exception("Unexpected error")
        sys.exit(1)


@cli.command()
@click.argument('program_file', type=click.Path(exists=True))
@click.option('--template', '-t', type=click.Path(exists=True), help='Custom template')
@click.option('--output', '-o', type=click.Path(), help='Output file')
def render(program_file: str, template: Optional[str], output: Optional[str]):
    """
    Render a previously extracted program file with a template.

    PROGRAM_FILE should be a JSON file containing program data.
    """
    try:
        import json
        from datetime import datetime

        console.print(f"\n[bold cyan]Rendering Template[/bold cyan]\n")

        # Load program data
        program_data = json.loads(Path(program_file).read_text())

        # Convert ISO datetime strings back to datetime objects
        if 'extracted_at' in program_data:
            program_data['extracted_at'] = datetime.fromisoformat(
                program_data['extracted_at'].replace('Z', '+00:00')
            )

        program = BugBountyProgram(**program_data)

        # Render template
        renderer = TemplateRenderer()
        template_name = Path(template).name if template else None
        rendered = renderer.render_program(program, template_name)

        # Output
        if output:
            Path(output).write_text(rendered, encoding='utf-8')
            console.print(f"[green]✓[/green] Rendered to: [cyan]{output}[/cyan]\n")
        else:
            console.print(rendered)

    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        logging.exception("Render failed")
        sys.exit(1)


@cli.command()
def config():
    """Display current configuration."""
    console.print("\n[bold cyan]Current Configuration[/bold cyan]\n")
    console.print(f"[yellow]AI Provider:[/yellow] {settings.ai_provider}")
    console.print(f"[yellow]AI Model:[/yellow] {settings.ai_model}")
    console.print(f"[yellow]Output Directory:[/yellow] {settings.output_dir}")
    console.print(f"[yellow]Template Directory:[/yellow] {settings.template_dir}")
    console.print(f"[yellow]Log Level:[/yellow] {settings.log_level}")
    console.print(f"[yellow]Request Timeout:[/yellow] {settings.request_timeout}s")
    console.print(f"[yellow]Max Retries:[/yellow] {settings.max_retries}\n")


if __name__ == '__main__':
    cli()
