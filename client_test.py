import asyncio
from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.session import ClientSession
import mcp.types as types

async def run_client():
    # Configure parameters to spawn the server command
    server_params = StdioServerParameters(
        command="uv",
        args=["run", "mcp_server.py"],
        env=None
    )
    
    print("Connecting to MCP Server...")
    # 1. Connect over Stdio transport
    async with stdio_client(server_params) as (read_stream, write_stream):
        # 2. Open Client Session
        async with ClientSession(read_stream, write_stream) as session:
            # 3. Initialize connection
            await session.initialize()
            print("\n--- Connection Initialized ---")
            
            # 4. List Prompts
            print("\n[Client] Listing available prompts...")
            prompts_result = await session.list_prompts()
            print(f"Server available prompts: {prompts_result.prompts if hasattr(prompts_result, 'prompts') else prompts_result}")
            
            # 5. Get Prompt
            print("\n[Client] Testing 'defect_summary' with sample data...")
            sample_args = {
                "bug_description": "The login button is unresponsive on mobile viewports.",
                "severity": "high"
            }
            
            prompt_result = await session.get_prompt(
                name="defect_summary",
                arguments=sample_args
            )
            
            print("\n--- Response from @get_prompt ---")
            # Usually returns a list of PromptMessage objects
            messages = prompt_result.messages if hasattr(prompt_result, 'messages') else prompt_result
            if messages:
                for msg in messages:
                    print(f"Role: {msg.role}")
                    print(f"Content:\n{msg.content.text if hasattr(msg.content, 'text') else msg.content}")
            else:
                print("No messages returned.")

if __name__ == "__main__":
    asyncio.run(run_client())
