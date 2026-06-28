import os
from pathlib import Path

import typer
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
from jinja2 import Environment, FileSystemLoader

load_dotenv()

# Basic setup - API Key, Prompt directory, Model name
API_KEY = os.getenv("GEMINI_API_KEY")
PROMPT_DIR = Path(__file__).parent / "prompts"
MODEL = "gemini-2.5-flash"

app = typer.Typer(name="🔍 PyLens", help="Zoom into Python Concept")
client: genai.Client | None = None
prompt_env = Environment(loader=FileSystemLoader(PROMPT_DIR))


def _setup_client(api_key: str) -> genai.Client:
    """
    Set up the AI client
    :param api_key: API key
    :return: AI client
    """
    if not api_key:
        raise ValueError("Missing API Key")
    return genai.Client(api_key=api_key)


def render_template(template_name: str, **kwargs) -> str:
    """
    Render the mentioned template from the prompt folder.
    :param template_name: name of the template
    :param kwargs: placeholder in the template
    :return: formatted prompt
    """
    template = prompt_env.get_template(template_name)
    return template.render(**kwargs)

def build_prompt(concept: str) -> str:
    """
    Build the prompt by filling the placeholder.
    :param concept: name of the python concept
    :return: formatted prompt
    """
    return render_template("few_shot.j2", concept=concept)

def get_system_prompt() -> str:
    """
    Get the system prompt.
    :return: system prompt
    """
    return render_template("system.j2")

def stream_concept(concept: str)-> None:
    """
    Get the response from the AI client and print the stream of response.
    :param concept: name of the python concept
    :return: None
    """
    global client
    if client is None:
        raise ValueError("AI Client is not setup")

    typer.echo(f"\n🔍 PyLens: {concept}")
    typer.echo("-"*50)
    try:
        stream = client.models.generate_content_stream(
            model=MODEL,
            contents=build_prompt(concept),
            config=types.GenerateContentConfig(
                system_instruction=get_system_prompt(),
                temperature=0.2,
                top_p=0.95,
                thinking_config=types.ThinkingConfig(
                    thinking_budget=512
                )
            )
        )

        last_chunk = None
        for chunk in stream:
            if chunk.text:
                typer.echo(chunk.text, nl=False)
            last_chunk = chunk

        typer.echo("\n")

        if last_chunk and last_chunk.usage_metadata:
            metadata = last_chunk.usage_metadata
            typer.secho(
                f"Token:\nInput: {metadata.prompt_token_count}\n"
                f"Thinking: {getattr(metadata, 'thoughts_token_count', 0)}\n"
                f"Output: {metadata.candidates_token_count}\n"
                f"Total: {metadata.total_token_count}\n",
                fg=typer.colors.BRIGHT_BLACK
            )
    except errors.APIError as e:
        typer.secho(f"❌ API error - {e.code} - {e.message}\n", fg=typer.colors.RED, err=True)
        raise typer.exit(code=1)
    except errors.ServerError as e:
        typer.secho(f"❌ Server error - retry: {e.message}\n", fg=typer.colors.RED, err=True)
        raise typer.exit(code=1)


@app.command(name="explain")
def explain(
    concept: str | None = typer.Argument(None, help="Python concept to explain (e.g. 'Decorator', 'GIL', 'Generators'")
):
    """
    Explain a Python concept with step-by-step reasoning.
    Run without arguments to interactive mode.
    :param concept: name of the python concept
    """
    global client
    if client is None:
        client = _setup_client(API_KEY)
    if concept:
        stream_concept(concept)
    else:
        typer.echo("🔍 PyLens - Python Concept Explorer")
        typer.echo("Type a concept to explore it. Type 'exit' to quit.\n")

        while True:
            try:
                concept = typer.prompt("Concept")
            except (KeyboardInterrupt, EOFError):
                typer.echo("\n👋🏻 Goodbye!")
                raise typer.Exit()
            if not concept.strip():
                continue
            elif concept.strip().lower() in ('quit', 'q', 'exit'):
                typer.echo("\n👋🏻 Goodbye!")
                raise typer.Exit()
            else:
                stream_concept(concept)


if __name__ == '__main__':
    app()
