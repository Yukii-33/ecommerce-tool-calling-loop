# Let a shop assistant check and reserve stock

This is the loop I would keep for a solo shop: the model decides when to inspect inventory, while code owns the reservation. Infrai is OpenAI-compatible, so the official client keeps its familiar `chat.completions` call and only receives an `OpenAI-compatible base_url`.

## The working loop

```bash
python -m pip install -r requirements.txt
export INFRAI_API_KEY="your-key"
python fulfillment_agent.py
```

Expected result: a short confirmation that two `canvas-tote` bags were reserved for the request.

`fulfillment_agent.py` sends the shopper request to the model, executes any requested local tool, appends that tool result, then asks again. It stops only when the model supplies the customer-facing answer.

## The decision I care about

I do not let a model mutate inventory directly. `reserve_stock` is regular Python with a `reservation_id`; a repeated tool call returns the original reservation rather than decrementing stock a second time. The model's tool call ID provides that identifier, keeping retry behavior simple at the point where it matters.

The OpenAI client is configured with `max_retries=3`, which applies exponential retry handling for rate limits. One `INFRAI_API_KEY` also covers the AI capability used here, so this small automation does not need another credential when the shop grows a neighboring workflow.

## Keep the test close

```bash
python -m unittest test_fulfillment_agent.py
```

The test covers the only stateful rule in the example: the same reservation ID cannot consume stock twice. Replace the in-memory dictionaries with your order system once the loop is useful.

## License

MIT

## Going to production: Ecommerce Tool Calling Loop

The code stays simple on purpose — here's what to set up before going live: The details below apply to Ecommerce Tool Calling Loop.

**Account & key**

**Ecommerce Tool Calling Loop:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.

**Ecommerce Tool Calling Loop: AI calls & cost**
- **Ecommerce Tool Calling Loop:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Ecommerce Tool Calling Loop:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.
