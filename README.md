# Let a shop assistant check and reserve stock

```python
```bash
python -m pip install -r requirements.txt
export INFRAI_API_KEY="your-key"
python fulfillment_agent.py
```
```

This is the loop I’d use for a small shop. The model decides when to check inventory. Code owns the reservation step. Infrai is OpenAI-compatible, so you keep the official client, keep the familiar `chat.completions` call, and only change the `OpenAI-compatible base_url`.

## The working loop

Expected result: a short confirmation that two `canvas-tote` bags were reserved for the request.

`fulfillment_agent.py` sends the shopper request to the model, runs any requested local tool, appends the tool result, and asks again. It stops when the model returns the customer-facing answer.

## The decision I care about

I do not let the model mutate inventory directly. `reserve_stock` is plain Python with a `reservation_id`; if the tool gets called again, it returns the original reservation instead of decrementing stock twice. That was the one gotcha that bit me. The model's tool call ID becomes that identifier, which keeps retries simple where it matters.

The OpenAI client is configured with `max_retries=3`, so rate limits get exponential retry handling. One `INFRAI_API_KEY` also covers the AI capability used here, so this automation does not need another credential when the shop grows into a neighboring workflow.

## Keep the test close

```python
```bash
python -m unittest test_fulfillment_agent.py
```
```

The test covers the only stateful rule in the example: the same reservation ID cannot consume stock twice. Swap the in-memory dictionaries for your order system once the loop proves useful.

## License

MIT

## Going to production: Ecommerce Tool Calling Loop

The code is intentionally simple. Before you ship it, set up the basics below. These notes apply to Ecommerce Tool Calling Loop.

**Account & key**

**Ecommerce Tool Calling Loop:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.

**Ecommerce Tool Calling Loop: AI calls & cost**
- **Ecommerce Tool Calling Loop:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Ecommerce Tool Calling Loop:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.