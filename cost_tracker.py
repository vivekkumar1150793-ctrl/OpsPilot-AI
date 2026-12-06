
"""
OpsPilot AI - Estimated LLM Cost Observability

Estimates costs from recorded token consumption.
Does not make additional API calls.
"""

MODEL_PRICING = {

    "gpt-4.1-mini": {
        "input_per_million": 0.40,
        "output_per_million": 1.60
    },

    "gpt-4.1-mini-2025-04-14": {
        "input_per_million": 0.40,
        "output_per_million": 1.60
    }
}


def estimate_llm_cost(
    model,
    input_tokens,
    output_tokens
):

    pricing = MODEL_PRICING.get(model)

    if pricing is None:
        return None

    if input_tokens < 0 or output_tokens < 0:
        raise ValueError(
            "Token counts cannot be negative."
        )

    input_cost = (
        input_tokens
        * pricing["input_per_million"]
        / 1_000_000
    )

    output_cost = (
        output_tokens
        * pricing["output_per_million"]
        / 1_000_000
    )

    return {
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "input_cost_usd": round(input_cost, 8),
        "output_cost_usd": round(output_cost, 8),
        "total_cost_usd": round(
            input_cost + output_cost,
            8
        ),
        "estimated": True
    }


if __name__ == "__main__":

    result = estimate_llm_cost(
        model="gpt-4.1-mini",
        input_tokens=6258,
        output_tokens=863
    )

    print("OpsPilot AI - Cost Estimation Test")

    print(
        f"Input cost: "
        f"${result['input_cost_usd']:.6f}"
    )

    print(
        f"Output cost: "
        f"${result['output_cost_usd']:.6f}"
    )

    print(
        f"Total estimated LLM cost: "
        f"${result['total_cost_usd']:.6f}"
    )

    assert abs(
        result["total_cost_usd"] - 0.003884
    ) < 0.00000001

    assert estimate_llm_cost(
        "unknown-model", 100, 100
    ) is None

    print("Cost calculation tests passed.")
