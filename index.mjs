const stop = new Set("a an the is are in of on what when how where can i do to does and for".split(" "));
const tokens = s => new Set((s.toLowerCase().match(/[\p{L}\p{N}]+/gu) ?? []).filter(t => !stop.has(t)));
export function retrieve(question, docs, limit = 3) {
  const query = [...tokens(question)];
  const passages = docs.flatMap(doc => doc.text.split(/\n\s*\n/).map((text,index) =>
    ({source:doc.id + "#" + (index+1), text:text.trim(), words:tokens(text)})));
  return passages.map(({source,text,words}) => ({
    source,text,score:query.reduce((sum, word) => {
      const frequency = passages.filter(p => p.words.has(word)).length;
      return sum + (words.has(word) ? Math.log(1 + passages.length / (1 + frequency)) : 0);
    },0)
  })).filter(p => p.score > 0).sort((a,b) => b.score-a.score ||
    a.source.localeCompare(b.source)).slice(0,limit);
}
export async function answer(question, docs, generate) {
  const evidence = retrieve(question,docs);
  if (!evidence.length) return {answer:"Insufficient evidence.", citations:[]};
  if (!generate) return {answer:evidence[0].text, citations:[evidence[0].source]};
  const result = await generate({question,evidence});
  if (!result?.answer?.trim() || !Array.isArray(result.citations) || !result.citations.length ||
      result.citations.some(id => !evidence.some(p => p.source === id)))
    return {answer:"Insufficient evidence.", citations:[]};
  return result;
}
