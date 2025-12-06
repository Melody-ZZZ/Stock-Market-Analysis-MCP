"""MCP Chatbot - A chatbot that connects to MCP servers and provides AI-powered assistance.

This module provides a chatbot interface that can connect to multiple MCP (Model Context Protocol)
servers, execute tools, access resources, and run prompts through Anthropic's Claude API.
"""

import asyncio
import json
from contextlib import AsyncExitStack
from pathlib import Path
from typing import Any

import nest_asyncio
from anthropic import Anthropic
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.sse import sse_client
from mcp.client.stdio import stdio_client

nest_asyncio.apply()

load_dotenv()

PATH_TO_SERVER_CONFIG = Path(__file__).parent.parent / "server_config.json"


class MCPChatBot:
    """MCP Chatbot that connects to MCP servers and provides AI-powered assistance.

    This class manages connections to multiple MCP servers, provides tools for
    interacting with them, and integrates with Anthropic's Claude API for
    natural language processing.
    """

    def __init__(self) -> None:
        """Initialize the MCP Chatbot.

        Sets up the exit stack for managing async contexts, initializes the Anthropic client,
        and prepares data structures for tools, prompts, and sessions.
        """
        self.exit_stack = AsyncExitStack()
        self.anthropic = Anthropic()
        # Tools list required for Anthropic API
        self.available_tools = []
        # Prompts list for quick display
        self.available_prompts = []
        # Sessions dict maps tool/prompt names or resource URIs to MCP client sessions
        self.sessions = {}

    async def connect_to_server(
        self, server_name: str, server_config: dict[str, Any]
    ) -> None:
        """Connect to a specific MCP server.

        Args:
            server_name: Name of the server to connect to
            server_config: Configuration dictionary for the server
        """
        try:
            # Prefer SSE if explicitly configured
            if "sse_url" in server_config:
                url = server_config.get("sse_url")
                read, write = await self.exit_stack.enter_async_context(
                    sse_client(url=url)
                )
            else:
                params = StdioServerParameters(
                    command=server_config["command"], args=server_config.get("args", [])
                )
                read, write = await self.exit_stack.enter_async_context(
                    stdio_client(params)
                )

            session = await self.exit_stack.enter_async_context(
                ClientSession(read, write)
            )
            await session.initialize()

            try:
                # List available tools
                response = await session.list_tools()
                for tool in response.tools:
                    self.sessions[tool.name] = session
                    self.available_tools.append(
                        {
                            "name": tool.name,
                            "description": tool.description,
                            "input_schema": tool.inputSchema,
                        }
                    )

                # List available prompts
                prompts_response = await session.list_prompts()
                if prompts_response and prompts_response.prompts:
                    for prompt in prompts_response.prompts:
                        self.sessions[prompt.name] = session
                        self.available_prompts.append(
                            {
                                "name": prompt.name,
                                "description": prompt.description,
                                "arguments": prompt.arguments,
                            }
                        )
                # List available resources
                resources_response = await session.list_resources()
                if resources_response and resources_response.resources:
                    for resource in resources_response.resources:
                        resource_uri = str(resource.uri)
                        self.sessions[resource_uri] = session

            except Exception as e:
                print(f"Error {e}")

        except Exception as e:
            print(f"Error connecting to {server_name}: {e}")

    async def connect_to_servers(self) -> None:
        """Connect to all configured MCP servers.

        Reads the server configuration file and connects to each configured server.
        """
        try:
            with PATH_TO_SERVER_CONFIG.open() as file:
                data = json.load(file)
            servers = data.get("mcpServers", {})
            for server_name, server_config in servers.items():
                await self.connect_to_server(server_name, server_config)
        except Exception as e:
            print(f"Error loading server config: {e}")
            raise

    async def process_query(self, query: str) -> None:
        """Process a user query through the AI model.

        Args:
            query: The user's query string
        """
        messages = [{"role": "user", "content": query}]

        while True:
            response = self.anthropic.messages.create(
                max_tokens=2024,
                model="claude-sonnet-4-5",
                tools=self.available_tools,
                messages=messages,
            )

            assistant_content = []
            tool_results = []

            for content in response.content:
                if content.type == "text":
                    print(content.text)
                    assistant_content.append(content)
                elif content.type == "tool_use":
                    assistant_content.append(content)

                    # Get session and call tool
                    session = self.sessions.get(content.name)
                    if not session:
                        print(f"Tool '{content.name}' not found.")
                        tool_results.append(
                            {
                                "type": "tool_result",
                                "tool_use_id": content.id,
                                "content": f"Tool '{content.name}' not found.",
                                "is_error": True,
                            }
                        )
                    else:
                        try:
                            result = await session.call_tool(
                                content.name, arguments=content.input
                            )
                            tool_results.append(
                                {
                                    "type": "tool_result",
                                    "tool_use_id": content.id,
                                    "content": result.content,
                                }
                            )
                        except Exception as e:
                            print(f"Error calling tool {content.name}: {e}")
                            tool_results.append(
                                {
                                    "type": "tool_result",
                                    "tool_use_id": content.id,
                                    "content": f"Error: {str(e)}",
                                    "is_error": True,
                                }
                            )

            # Add assistant message with all content
            messages.append({"role": "assistant", "content": assistant_content})

            # Add tool results if any
            if tool_results:
                messages.append({"role": "user", "content": tool_results})
            else:
                # No tools were used, exit the loop
                break

    async def get_resource(self, resource_uri: str) -> None:
        """Get and display a resource from an MCP server.

        Args:
            resource_uri: URI of the resource to retrieve
        """
        session = self.sessions.get(resource_uri)

        # Fallback for papers URIs - try any papers resource session
        if not session and resource_uri.startswith("papers://"):
            for uri, sess in self.sessions.items():
                if uri.startswith("papers://"):
                    session = sess
                    break

        if not session:
            print(f"Resource '{resource_uri}' not found.")
            return

        try:
            result = await session.read_resource(uri=resource_uri)
            if result and result.contents:
                print(f"\nResource: {resource_uri}")
                print("Content:")
                print(result.contents[0].text)
            else:
                print("No content available.")
        except Exception as e:
            print(f"Error: {e}")

    async def list_prompts(self) -> None:
        """List all available prompts."""
        if not self.available_prompts:
            print("No prompts available.")
            return

        print("\nAvailable prompts:")
        for prompt in self.available_prompts:
            print(f"- {prompt['name']}: {prompt['description']}")
            if prompt["arguments"]:
                print("  Arguments:")
                for arg in prompt["arguments"]:
                    arg_name = arg.name if hasattr(arg, "name") else arg.get("name", "")
                    print(f"    - {arg_name}")

    async def execute_prompt(self, prompt_name: str, args: dict[str, str]) -> None:
        """Execute a prompt with the given arguments.

        Args:
            prompt_name: Name of the prompt to execute
            args: Dictionary of arguments for the prompt
        """
        """Execute a prompt with the given arguments."""
        session = self.sessions.get(prompt_name)
        if not session:
            print(f"Prompt '{prompt_name}' not found.")
            return

        try:
            result = await session.get_prompt(prompt_name, arguments=args)
            if result and result.messages:
                prompt_content = result.messages[0].content

                # Extract text from content (handles different formats)
                if isinstance(prompt_content, str):
                    text = prompt_content
                elif hasattr(prompt_content, "text"):
                    text = prompt_content.text
                else:
                    # Handle list of content items
                    text = " ".join(
                        item.text if hasattr(item, "text") else str(item)
                        for item in prompt_content
                    )

                print(f"\nExecuting prompt '{prompt_name}'...")
                await self.process_query(text)
        except Exception as e:
            print(f"Error: {e}")

    async def chat_loop(self) -> None:
        """Run the main chat loop for user interaction.

        Provides an interactive command-line interface for querying the AI,
        accessing resources, and executing prompts.
        """
        print("\nMCP Chatbot Started!")
        print("Type your queries or 'quit' to exit.")
        print("Use @folders to see available topics")
        print("Use @<topic> to search papers in that topic")
        print("Use /prompts to list available prompts")
        print("Use /prompt <name> <arg1=value1> to execute a prompt")

        while True:
            try:
                # Try to get input, handle both interactive and non-interactive modes
                try:
                    query = input("\nQuery: ").strip()
                except EOFError:
                    # If we can't get interactive input, try to read from stdin
                    import sys

                    if not sys.stdin.isatty():
                        query = sys.stdin.readline().strip()
                        if not query:
                            print("\nExiting chatbot...")
                            break
                    else:
                        print("\nExiting chatbot...")
                        break

                if not query:
                    continue

                if query.lower() == "quit":
                    break
            except (EOFError, KeyboardInterrupt):
                print("\nExiting chatbot...")
                break

            try:
                # Check for @resource syntax first
                if query.startswith("@"):
                    # Remove @ sign
                    topic = query[1:]
                    if topic == "folders":
                        resource_uri = "papers://folders"
                    else:
                        resource_uri = f"papers://{topic}"
                    await self.get_resource(resource_uri)
                    continue

                # Check for /command syntax
                if query.startswith("/"):
                    parts = query.split()
                    command = parts[0].lower()

                    if command == "/prompts":
                        await self.list_prompts()
                    elif command == "/prompt":
                        MIN_PROMPT_ARGS = 2
                        if len(parts) < MIN_PROMPT_ARGS:
                            print("Usage: /prompt <name> <arg1=value1> <arg2=value2>")
                            continue

                        prompt_name = parts[1]
                        args = {}

                        # Parse arguments - handle quoted values
                        import shlex

                        try:
                            # Rejoin the parts and parse with shlex to handle quotes
                            args_string = " ".join(parts[2:])
                            parsed_args = shlex.split(args_string)

                            for arg in parsed_args:
                                if "=" in arg:
                                    key, value = arg.split("=", 1)
                                    # Remove quotes if present
                                    if value.startswith('"') and value.endswith('"'):
                                        value = value[1:-1]
                                    elif value.startswith("'") and value.endswith("'"):
                                        value = value[1:-1]
                                    args[key] = value
                        except Exception as e:
                            print(f"Error parsing arguments: {e}")
                            continue

                        await self.execute_prompt(prompt_name, args)
                    else:
                        print(f"Unknown command: {command}")
                    continue

                await self.process_query(query)

            except Exception as e:
                print(f"\nError: {str(e)}")

    async def cleanup(self) -> None:
        """Clean up resources and close all connections.

        Closes the async exit stack, which will clean up all MCP server connections.
        """
        await self.exit_stack.aclose()


async def main() -> None:
    """Main entry point for the MCP Chatbot application.

    Initializes the chatbot, connects to servers, runs the chat loop,
    and ensures proper cleanup on exit.
    """
    chatbot = MCPChatBot()
    try:
        await chatbot.connect_to_servers()
        await chatbot.chat_loop()
    finally:
        await chatbot.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
