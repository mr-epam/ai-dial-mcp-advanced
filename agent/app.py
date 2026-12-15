import asyncio
import json
import os

from agent.clients.custom_mcp_client import CustomMCPClient
from agent.clients.mcp_client import MCPClient
from agent.clients.dial_client import DialClient
from agent.models.message import Message, Role

DIAL_ENDPOINT = os.getenv("DIAL_API_ENDPOINT", "https://ai-proxy.lab.epam.com")
DIAL_API_KEY = os.getenv("DIAL_API_KEY", "your_api_key_here")

MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8006/mcp")
DDG_MCP_URL = os.getenv('DDG_MCP_URL', "http://localhost:8051/mcp")

async def main():
    #TODO:
    # 1. Take a look what applies DialClient
    # 2. Create empty list where you save tools from MCP Servers later
    tools = []
    tool_clients = {}
    
    # 3. Create empty dict where where key is str (tool name) and value is instance of MCPClient or CustomMCPClient
    mcp_clients = {}  # key is str (tool name), value is instance of MCPClient or CustomMCPClient
    
    # 4. Create UMS MCPClient, url is `http://localhost:8006/mcp` (use static method create and don't forget that its async)
    # ums_mcp_client = await MCPClient.create(MCP_SERVER_URL)
    ums_mcp_client = await CustomMCPClient.create(MCP_SERVER_URL)
    mcp_clients["ums"] = ums_mcp_client
    
    # 5. Collect tools and dict [tool name, mcp client]
    ums_tools = await ums_mcp_client.get_tools()
    tools.extend(ums_tools)
    for tool in ums_tools:
        tool_clients[tool["function"]["name"]] = ums_mcp_client

    print("\nAvailable MCP Tools:")
    for tool in tools:
        print(json.dumps(tool, indent=2))
    
    # 6. Do steps 4 and 5 for `https://remote.mcpservers.org/fetch/mcp`
    
    # remote_mcp_client = await MCPClient.create("https://remote.mcpservers.org/fetch/mcp")
    # remote_mcp_client = await MCPClient.create("https://livewebdata.com/mcp")
    # mcp_clients["remote"] = remote_mcp_client
    # remote_mcp_tools = await remote_mcp_client.get_tools()
    # tools.extend(remote_mcp_tools)
    # for tool in remote_mcp_tools:
    #     tool_clients[tool["function"]["name"]] = remote_mcp_client

    # print("\nAvailable remote MCP Tools:")
    # for tool in tools:
    #     print(json.dumps(tool, indent=2))

    ddg_mcp_client = await MCPClient.create(DDG_MCP_URL)
    mcp_clients["ddg"] = ddg_mcp_client
    ddg_tools = await ddg_mcp_client.get_tools()
    tools.extend(ddg_tools)
    for tool in ddg_tools:
        tool_clients[tool["function"]["name"]] = ddg_mcp_client

    print("\nAvailable remote MCP Tools:")
    for tool in tools:
        print(json.dumps(tool, indent=2))

    # 7. Create DialClient, endpoint is `https://ai-proxy.lab.epam.com`
    dial_client = DialClient(
            endpoint=DIAL_ENDPOINT,
            api_key=DIAL_API_KEY,
            tools=tools,
            tool_name_client_map=tool_clients            
            )

    # 8. Create array with Messages and add there System message with simple instructions for LLM that it should help to handle user request
    messages = [
        Message(role=Role.SYSTEM, content="You are an assistant that helps to handle user requests.")
    ]

    # 9. Create simple console chat (as we done in previous tasks)
    # raise NotImplementedError()
    print("\nYou can start chatting with the AI assistant now! Type 'exit' to quit.")
    try:
        while True:
            user_input = input("👤: ")
            if user_input.lower() == "exit":
                print("Exiting chat. Goodbye!")
                break

            messages.append(Message(role=Role.USER, content=user_input))
            ai_message: Message = await dial_client.get_completion(messages)
            messages.append(ai_message)
            # print(f"🤖: {ai_message.content}")
    finally:
        for client in mcp_clients.values():
            await client.close()

if __name__ == "__main__":
    asyncio.run(main())


# Check if Arkadiy Dobkin present as a user, if not then search info about him in the web and add him