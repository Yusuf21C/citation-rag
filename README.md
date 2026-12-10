# Citation RAG

Local retrieval-augmented question answering with ranked passages, source IDs and abstention.

## Run the example and checks

Requires Node.js 20 or later. No dependencies or API key are needed.

```sh
node example.mjs
```

The example exits with a nonzero status if an assertion fails and otherwise prints sample JSON.

## Design

Documents are split into paragraphs. Terms are weighted by inverse passage frequency. The offline mode returns an extract with its source ID. Pass an async generation callback to `answer` to use a model. Returned citation IDs are checked against retrieved passages.
