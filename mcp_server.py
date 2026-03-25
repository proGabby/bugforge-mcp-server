from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Prompt, PromptArgument, PromptMessage, TextContent, GetPromptResult
import anyio

# Initialize the MCP server with a name your clients will recognize
app = Server("qa-prompt-server")

@app.list_prompts()
async def list_prompts():
    # This is what clients see when they call prompts/list
    return [
        Prompt(
            name="defect_summary",
            title="Defect Summary Generator",
            description="Generates a structured defect report from raw bug notes",
            arguments=[
                PromptArgument(
                    name="bug_description",
                    description="Raw notes or observations about the bug",
                    required=True   # Client must supply this — no fallback
                ),
                PromptArgument(
                    name="severity",
                    description="Bug severity: critical, high, medium, or low",
                    required=False  # Optional — prompt still works without it
                ),
            ],
        )
    ]

@app.get_prompt()
async def get_prompt(name: str, arguments: dict):
    # Pull the supplied argument values (or fall back to sensible defaults)
    bug = arguments.get("bug_description", "")
    severity = arguments.get("severity", "unspecified")

    # Build the instruction that gets sent to the model
    instruction = f"""
    You are a QA engineer writing a defect report.
    Severity: {severity}
    Bug Notes: {bug}

    Produce a structured report with: Summary, Steps to Reproduce,
    Expected vs Actual Result, and Suggested Priority.
    """

    return GetPromptResult(
        messages=[
            # role: "user" means this message comes from the user's side
            # of the conversation — the model will respond to it
            PromptMessage(
                role="user",
                content=TextContent(type="text", text=instruction.strip())
            )
        ]
    )

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

# Boot the server over stdio — standard transport for local MCP clients
if __name__ == "__main__":
    anyio.run(main)
