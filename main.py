"""Python port of citation-rag."""
import json
import asyncio
import math
import re


STOP = set("a an the is are in of on what when how where can i do to does and for".split())


def tokens(text):
    return set(re.findall(r"[^\W_]+", text.lower())) - STOP


def retrieve(question, docs, limit=3):
    query = tokens(question)
    passages = []
    for doc in docs:
        for index, content in enumerate(re.split(r"\n\s*\n", doc["text"]), 1):
            passages.append((f"{doc['id']}#{index}", content.strip(), tokens(content)))
    weights = {word: math.log1p(len(passages) / (1 + sum(word in words for _, _, words in passages))) for word in query}
    ranked = []
    for source, content, words in passages:
        score = sum(weights[word] for word in sorted(query & words))
        if score:
            ranked.append({"source": source, "text": content, "score": score})
    return sorted(ranked, key=lambda item: (-item["score"], item["source"]))[:limit]


async def answer(question, docs, generate=None):
    evidence = retrieve(question, docs)
    abstain = {"answer": "Insufficient evidence.", "citations": []}
    if not evidence:
        return abstain
    if generate is None:
        return {"answer": evidence[0]["text"], "citations": [evidence[0]["source"]]}
    result = await generate({"question": question, "evidence": evidence})
    if not isinstance(result, dict):
        return abstain
    content, citations = result.get("answer"), result.get("citations")
    sources = [passage["source"] for passage in evidence]
    if not isinstance(content, str) or not content.strip() or not isinstance(citations, list) or not citations or any(cite not in sources for cite in citations):
        return abstain
    return result


async def demo():
    docs = [{"id": "policy", "text": "Orders can be returned within 14 days.\n\nShipping takes five days."}]
    assert retrieve("How long is shipping?", docs)[0]["source"] == "policy#2"
    assert not (await answer("Quantum mechanics?", docs))["citations"]

    async def fabricated(_):
        return {"answer": "Soon", "citations": ["fake"]}

    assert not (await answer("When is shipping?", docs, fabricated))["citations"]
    return await answer("When is shipping?", docs)

if __name__ == "__main__":
    print(json.dumps(asyncio.run(demo()), indent=2))
