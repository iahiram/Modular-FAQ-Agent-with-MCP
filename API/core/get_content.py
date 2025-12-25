async def get_content(agent_executor, inputs, config):
    """
    Iterates through the agent stream and returns only the final coherent AI response.
    It filters out messages that are purely tool calls.
    """
    final_response = ""
    async for chunk in agent_executor.astream(inputs, config, stream_mode="values"):
        messages = chunk.get("messages", [])
        if not messages:
            continue
            
        last_msg = messages[-1]
        
        # If the last message is from the AI
        if last_msg.type == "ai":
            # If it has tool_calls, it's not the final "answer" to the user
            if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
                continue
            
            # If the content contains tool-like tags but no actual tool_calls metadata,
            # it might be a small model hallucinating a tool call in text.
            # We try to keep it as final_response but hopefully the graph continues.
            if last_msg.content:
                final_response = last_msg.content
                
    return final_response
