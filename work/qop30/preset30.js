// Only a local foreground conversation with the workbench. Do not set fields on helper requests.
function sampleForeground30(request, config, local) {
  if (!local || !request || request.model !== 'qwen4-local' || request.stream !== true) return request;
  if (!/^http:\/\/127\.0\.0\.1:\d+\/v1\/?$/.test(config?.baseUrl || "")) return request;
  if (!Array.isArray(request.tools) || !request.tools.some(t => t?.function?.name === "mcp__local_workbench__read_source")) return request;
  if (request.response_format || request.grammar || request.tool_choice === 'required') return request;
  const history=request.messages || [], input=history[history.length-1]?.content;
  const isHint=s => typeof s==="string" && s.includes("[SUGGESTION MODE:");
  if (isHint(input) || (Array.isArray(input) && input.some(v=>isHint(v?.text)))) return request;
  const effort = request.reasoning_effort ?? request.chat_template_kwargs?.reasoning_effort;
  if (!['xhigh','high','low','off','none'].includes(effort)) return request;
  const thinking=effort!=='none' && effort!=='off' && request.chat_template_kwargs?.enable_thinking!==false;
  const fields=['temperature','top_p','top_k','min_p','repeat_penalty','repetition_penalty','presence_penalty','frequency_penalty'];
  if (fields.some(key=>request[key] != null)) return request;
  return {...request,temperature:thinking?1.0:0.7,top_p:thinking?0.95:0.80,top_k:20,min_p:0.0,presence_penalty:thinking?0.0:1.5,repeat_penalty:1.0};
}
