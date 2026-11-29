#=================================== First Solution =========================================#
#                                                                                            #
#     This is the normal for AI-Agent using tool creation and tool call from AI-Agent.       #
#                                                                                            #
#=================================== First Solution =========================================#
calculator_tool = {
    "type": "function",
    "name": "calculate",
    "description": "Calculates a mathematical expression.",
    "parameters": {
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "The mathematical expression such as 25 * 4",
            }
        },
        "required": ["expression"],
        "additionalProperties": False,
    }
}   
#=================================== First Solution =========================================#