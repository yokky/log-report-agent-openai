import json
import boto3
from botocore.config import Config

from config import AWS_REGION, AWS_PROFILE, MODEL_ID
from tools import TOOL_FUNCTIONS, TOOL_SCHEMAS
from prompts.templates import SYSTEM_PROMPT

MAX_ITERATIONS = 20


def run_agent(user_prompt: str):
    session = boto3.Session(profile_name=AWS_PROFILE, region_name=AWS_REGION)
    client = session.client(
        "bedrock-runtime",
        config=Config(read_timeout=300),
    )

    messages = [
        {"role": "user", "content": [{"text": user_prompt}]},
    ]
    system = [{"text": SYSTEM_PROMPT}]
    tool_config = {"tools": TOOL_SCHEMAS}

    for _ in range(MAX_ITERATIONS):
        response = client.converse_stream(
            modelId=MODEL_ID,
            messages=messages,
            system=system,
            toolConfig=tool_config,
        )

        assistant_content = []
        current_tool_use = None
        text_parts = []

        for event in response["stream"]:
            if "contentBlockStart" in event:
                start = event["contentBlockStart"]["start"]
                if "toolUse" in start:
                    current_tool_use = {
                        "toolUseId": start["toolUse"]["toolUseId"],
                        "name": start["toolUse"]["name"],
                        "input_json": "",
                    }
            elif "contentBlockDelta" in event:
                delta = event["contentBlockDelta"]["delta"]
                if "text" in delta:
                    print(delta["text"], end="", flush=True)
                    text_parts.append(delta["text"])
                elif "toolUse" in delta:
                    if current_tool_use:
                        current_tool_use["input_json"] += delta["toolUse"]["input"]
                        print(".", end="", flush=True)
            elif "contentBlockStop" in event:
                if text_parts:
                    assistant_content.append({"text": "".join(text_parts)})
                    text_parts = []
                if current_tool_use:
                    tool_input = json.loads(current_tool_use["input_json"]) if current_tool_use["input_json"] else {}
                    assistant_content.append({
                        "toolUse": {
                            "toolUseId": current_tool_use["toolUseId"],
                            "name": current_tool_use["name"],
                            "input": tool_input,
                        }
                    })
                    current_tool_use = None

        messages.append({"role": "assistant", "content": assistant_content})

        tool_results = []
        for block in assistant_content:
            if "toolUse" not in block:
                continue
            tool_use = block["toolUse"]
            func_name = tool_use["name"]
            args = tool_use["input"]
            print(f"\n[Tool Call] {func_name}({args})")

            func = TOOL_FUNCTIONS.get(func_name)
            if func:
                result = func(**args)
            else:
                result = f"Error: Unknown tool '{func_name}'"

            preview = result[:200] if len(result) > 200 else result
            print(f"[Tool Result] {func_name} -> {preview}")

            tool_results.append({
                "toolResult": {
                    "toolUseId": tool_use["toolUseId"],
                    "content": [{"text": result}],
                }
            })

        if not tool_results:
            print()
            return
        messages.append({"role": "user", "content": tool_results})

    print("\n[Warning] Max iterations reached")
