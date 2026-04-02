"""
Multi-LLM agent configuration for CurateAI.
Supports: Claude (Anthropic), GPT-4, GPT-3.5, Gemini, Llama
"""

import json
from typing import Any
from prompts import SYSTEM_PROMPT
import tools as tools_module
from llm_adapter import LLMAdapter
from config import get_active_provider, get_provider_info

# Define tools for Claude
TOOLS = [
    {
        "name": "identify_shopper",
        "description": "Identify a shopper by their social media handle (e.g., @priya_styles)",
        "input_schema": {
            "type": "object",
            "properties": {
                "social_handle": {
                    "type": "string",
                    "description": "The shopper's social media handle (with or without @)"
                }
            },
            "required": ["social_handle"]
        }
    },
    {
        "name": "search_catalog",
        "description": "Search for products by style description and optional category",
        "input_schema": {
            "type": "object",
            "properties": {
                "style_description": {
                    "type": "string",
                    "description": "What the shopper is looking for (e.g., 'red ethnic dress', 'casual jeans')"
                },
                "top_category": {
                    "type": "string",
                    "description": "Optional category filter: ethnic wear, western wear, footwear, accessories, casual wear"
                }
            },
            "required": ["style_description"]
        }
    },
    {
        "name": "get_product_details",
        "description": "Get full details of a specific product by ID",
        "input_schema": {
            "type": "object",
            "properties": {
                "product_id": {
                    "type": "string",
                    "description": "The product ID (e.g., P001)"
                }
            },
            "required": ["product_id"]
        }
    },
    {
        "name": "get_product_availability",
        "description": "Check a product's availability and pricing across all merchants",
        "input_schema": {
            "type": "object",
            "properties": {
                "product_id": {
                    "type": "string",
                    "description": "The product ID"
                }
            },
            "required": ["product_id"]
        }
    },
    {
        "name": "get_best_deal",
        "description": "Get the best (lowest) price for a product across all merchants",
        "input_schema": {
            "type": "object",
            "properties": {
                "product_id": {
                    "type": "string",
                    "description": "The product ID"
                }
            },
            "required": ["product_id"]
        }
    },
    {
        "name": "add_to_cart",
        "description": "Add a product to the shopper's cart",
        "input_schema": {
            "type": "object",
            "properties": {
                "social_handle": {
                    "type": "string",
                    "description": "Shopper's handle"
                },
                "product_id": {
                    "type": "string",
                    "description": "Product ID to add"
                },
                "quantity": {
                    "type": "integer",
                    "description": "Quantity (default: 1)"
                },
                "merchant": {
                    "type": "string",
                    "description": "Merchant to buy from (merchant_a, merchant_b, merchant_c). Uses best deal if not specified."
                }
            },
            "required": ["social_handle", "product_id"]
        }
    },
    {
        "name": "get_cart_contents",
        "description": "Get current cart contents and total for a shopper",
        "input_schema": {
            "type": "object",
            "properties": {
                "social_handle": {
                    "type": "string",
                    "description": "Shopper's handle"
                }
            },
            "required": ["social_handle"]
        }
    },
    {
        "name": "remove_from_cart",
        "description": "Remove a product from the cart",
        "input_schema": {
            "type": "object",
            "properties": {
                "social_handle": {
                    "type": "string",
                    "description": "Shopper's handle"
                },
                "product_id": {
                    "type": "string",
                    "description": "Product ID to remove"
                }
            },
            "required": ["social_handle", "product_id"]
        }
    },
    {
        "name": "clear_cart",
        "description": "Clear all items from the cart",
        "input_schema": {
            "type": "object",
            "properties": {
                "social_handle": {
                    "type": "string",
                    "description": "Shopper's handle"
                }
            },
            "required": ["social_handle"]
        }
    },
    {
        "name": "apply_coupon",
        "description": "Apply a coupon code to the cart",
        "input_schema": {
            "type": "object",
            "properties": {
                "social_handle": {
                    "type": "string",
                    "description": "Shopper's handle"
                },
                "coupon_code": {
                    "type": "string",
                    "description": "Coupon code to apply (e.g., SAVE10, FLAT200)"
                }
            },
            "required": ["social_handle", "coupon_code"]
        }
    },
    {
        "name": "process_payment",
        "description": "Process checkout and create an order",
        "input_schema": {
            "type": "object",
            "properties": {
                "social_handle": {
                    "type": "string",
                    "description": "Shopper's handle"
                },
                "amount": {
                    "type": "number",
                    "description": "Total payment amount"
                }
            },
            "required": ["social_handle", "amount"]
        }
    },
    {
        "name": "get_shopper_recommendations",
        "description": "Get personalized product recommendations for a shopper",
        "input_schema": {
            "type": "object",
            "properties": {
                "social_handle": {
                    "type": "string",
                    "description": "Shopper's handle"
                }
            },
            "required": ["social_handle"]
        }
    },
    {
        "name": "get_loyalty_info",
        "description": "Get shopper's loyalty tier, rewards balance, and status",
        "input_schema": {
            "type": "object",
            "properties": {
                "social_handle": {
                    "type": "string",
                    "description": "Shopper's handle"
                }
            },
            "required": ["social_handle"]
        }
    }
]


def execute_tool(tool_name: str, tool_input: dict) -> Any:
    """Execute a tool from the tools module."""
    if not hasattr(tools_module, tool_name):
        return {"error": f"Tool '{tool_name}' not found"}
    
    tool_func = getattr(tools_module, tool_name)
    try:
        result = tool_func(**tool_input)
        return result
    except Exception as e:
        return {"error": f"Tool execution failed: {str(e)}"}


def run_agent(user_message: str, conversation_history: list, provider: str = None) -> tuple[str, list[dict]]:
    """
    Run the agent with tool calling using the specified or active LLM provider.
    
    Args:
        user_message: The user's input message
        conversation_history: List of previous messages
        provider: LLM provider to use (claude, gpt-4, gpt-3.5, gemini, llama). Uses active if None.
    
    Returns:
        Tuple of (agent_response, updated_conversation_history)
    """
    
    # Use active provider if not specified
    if not provider:
        provider = get_active_provider()
    
    # Initialize LLM adapter
    try:
        llm = LLMAdapter(provider)
    except Exception as e:
        return f"❌ Error: Could not initialize {provider} - {str(e)}", conversation_history
    
    # Add user message to history
    conversation_history.append({
        "role": "user",
        "content": user_message
    })
    
    # Call LLM
    try:
        response = llm.call_llm(
            messages=conversation_history,
            tools=TOOLS if provider == "claude" else None,  # Only Claude supports tools natively
            temperature=0.7,
            max_tokens=1024
        )
    except Exception as e:
        return f"❌ Error calling LLM: {str(e)}", conversation_history
    
    # Process response based on provider
    if provider == "claude":
        # Claude has tool_use blocks - process them
        while hasattr(response, 'stop_reason') and response.stop_reason == "tool_use":
            # Extract tool use from response
            tool_use_block = next(
                (block for block in response.content if block.type == "tool_use"),
                None
            )
            
            if not tool_use_block:
                break
            
            # Execute tool
            tool_result = execute_tool(tool_use_block.name, tool_use_block.input)
            
            # Add assistant response to history
            conversation_history.append({
                "role": "assistant",
                "content": response.content
            })
            
            # Add tool result to history
            conversation_history.append({
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": tool_use_block.id,
                        "content": json.dumps(tool_result)
                    }
                ]
            })
            
            # Call LLM again with tool result
            response = llm.call_llm(
                messages=conversation_history,
                tools=TOOLS,
                temperature=0.7,
                max_tokens=1024
            )
        
        # Extract final text response
        final_response = ""
        for block in response.content:
            if hasattr(block, "text"):
                final_response += block.text
    else:
        # For other providers, extract text response directly
        try:
            final_response = llm.extract_text_response(response)
        except Exception as e:
            final_response = f"Error extracting response: {str(e)}"
    
    # Add final response to history
    conversation_history.append({
        "role": "assistant",
        "content": final_response
    })
    
    return final_response, conversation_history


def get_active_llm_info() -> dict:
    """Get information about the active LLM."""
    provider = get_active_provider()
    info = get_provider_info(provider)
    return {
        "provider": provider,
        "name": info["name"],
        "model": info["active_model"],
        "enabled": info["enabled"],
        "available": bool(info["has_api_key"])
    }
