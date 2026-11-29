import asyncio
from mcp.client.subscriptions import ToolsListChanged

from mcp import Client
from mcp.client.subscriptions import ResourceUpdated
from mcp.types import TextResourceContents

POLICY_URI = "policy://refund"


async def read_policy(client: Client):
    result = await client.read_resource(POLICY_URI)
    for content in result.contents:
        if isinstance(content, TextResourceContents):
            print("\nLATEST POLICY")
            print(content.text)


async def watch_policy(client: Client):
    async with client.listen(
        resource_subscriptions=[POLICY_URI],
        tools_list_changed=True
    ) as subscription:
        print("Subscription established.")
        print("Listening for policy changes...")
        print("Acknowledged filter:", subscription.honored)
        await read_policy(client)
        async for event in subscription:
            if isinstance(event, ResourceUpdated):
                print("\nPolicy update notification received!")
                print("Changed resource:", event.uri)
                await read_policy(client)

            if isinstance(event, ToolsListChanged):
                tools = await client.list_tools()
                print("Updated tools:")
                for tool in tools.tools:
                    print(tool.name)

    # async with client.listen(
    #     tools_list_changed=True
    # ) as subscription:
        # async for event in subscription:

async def main():
    async with Client(
        "http://127.0.0.1:8000/mcp"
    ) as client:

        await watch_policy(client)


if __name__ == "__main__":
    asyncio.run(main())
