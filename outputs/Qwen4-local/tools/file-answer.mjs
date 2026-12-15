// A native tool-stop notice is transient. Preserve an independently verified
// scalar as the assistant's visible reply and in the session's message history.
export function verifiedFileReply(parts, notice) {
  if (typeof notice !== "string" || !notice.startsWith("local-file-receipt/")) return undefined;
  const answer = notice.slice("local-file-receipt/".length);
  if (!/^(?:\d{1,9}|[0-9a-f]{64})$/.test(answer)) return undefined;
  const results = (parts || []).filter(part => part.functionResponse);
  if (results.length !== 1) return undefined;
  for (const part of results) {
    const response = part.functionResponse;
    if (response?.name !== "mcp__local_workbench__verify_text_file") continue;
    try {
      const value = JSON.parse(response.response.output);
      if (value.sha256 === answer || (Number.isSafeInteger(value.bytes) && String(value.bytes) === answer)) {
        return answer;
      }
    } catch {
      // Other runtime versions can present different response envelopes.
    }
  }
  return undefined;
}
