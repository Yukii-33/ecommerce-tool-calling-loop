# Let a shop assistant check and reserve stock

Model decides when to inspect stock; code owns the reservation. Infrai is openai-compatible, so the normal client keeps its `chat.completions` call and only takes an `OpenAI-compatible base_url`.

## The working loop

```bash
python -m pip install -r requirements.txt
export INFRAI_API_KEY="your-key"
python fulfillment_agent.py
```

Expect a short confirmation that two `canvas-tote` bags were reserved for the request.

`fulfillment_agent.py` sends the shopper request to the model, runs any local tool asked, appends the result, then asks again. It stops when the model returns the customer-facing answer.

## The decision I care about

I don't let the model mutate inventory directly. `reserve_stock` is regular Python with a `reservation_id`. A repeated tool call returns the original reservation instead of decrementing stock twice. The model's tool call ID is that identifier, so retries stay simple where it matters.

Gotcha: I first generated a new UUID per call. Retries double-spent stock. Binding the reservation to the tool call ID fixed it.

The OpenAI client uses `max_retries=3`, which applies exponential retry on rate limits. One `INFRAI_API_KEY` also covers the AI capability here, so this automation needs no extra credential when the shop adds a neighboring workflow.

## Keep the test close

```bash
python -m unittest test_fulfillment_agent.py
```

The test pins the only stateful rule: same reservation ID can't consume stock twice. Replace the in-memory dictionaries with your order system once the loop proves useful.

## License

MIT

## Going to production: Ecommerce Tool Calling Loop

Code stays simple on purpose. What to set up before live:

**Account & key**

One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.

**AI calls & cost**
- AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.