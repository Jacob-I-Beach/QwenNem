"""Asterwick English output constraint screen, used in the final replay."""
import re

# A restriction on what to look up, or "just" in conversation, does not
# constrain the answer. Recognize explicit output clauses, including units,
# independently of whether the person also requests a source.
_MARKUP = re.compile(
    r'^\s{0,3}>[^\n]*|[\x60]{3}[\s\S]*?(?:[\x60]{3}|$)|~~~[\s\S]*?(?:~~~|$)|'
    r'[\x60][^\x60\n]*[\x60]|"[^"\n]*"|“[^”\n]*”|‘[^’\n]*’|(?<!\w)\'[^\'\n]*\'(?!\w)',
    re.M,
)
_UNITS = r"(?:words?|sentences?|lines?|bullets?|points?|characters?|paragraphs?|rows?)"
_COUNT = (r"(?:a|single|a single|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
          r"thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|hundred|\d{1,5})")
_QUANTITY = rf"(?:(?:exactly|at most|up to|no more than|under|within|at least|less than|fewer than|only|just) )?{_COUNT}[ -](?:short |brief )?{_UNITS}"
_OUTPUT = r"(?:answer|reply|respond|return|give(?: me| us)?|show(?: me| us)?|send(?: me| us)?|output|print|say|list|write|provide|tell me|include|report|state)"
_BOUNDARY = r"(?:^|[.,;!?…:\n–—]\s*)(?:please )?"
_INPUT_VERB = (
    r"(?:use|using|research|consider|check|search|look|inspect|read|open|consult|compare|"
    r"explain|think|focus|discuss|pull|rely|analyze|find|verify|review|from|based|on|via)\b"
)
_FIELD = (
    r"(?:(?:the|a|an|its|their|my|your) )?(?:[\w/-]+ ){0,4}"
    r"(?:value|date|time|number|name|price|hours?|yes|no|answer|result|label|title|count|"
    r"code|links?|urls?|citations?|unit|address|year|amount|id|version|status|winner|json|csv|xml|"
    r"verdict|location|city|country|duration|cost|percentage|rate|total|day|month|score|symbol|"
    r"filename|command|quote|question|word|sentence|line|figure|publisher|author|source|temperature)s?"
)


def instructions(text):
    region = text if len(text) <= 16000 else text[:8000] + "\n" + text[-8000:]
    return re.sub(r"[^\S\n]+", " ", _MARKUP.sub(" ‹text› ", region)).strip().casefold()


def exact_output(text):
    t = instructions(text)
    if not t:
        return False
    # Filter negated/superseded output limits and discussion of examples.
    t = re.sub(r"\b(?:do not|don['’]?t|never|no need to|not) (?:limit|answer|respond|reply|restrict|summarize|return|keep|give|say)\b[^\n.;?!]*", " ", t)
    # A reported length rule describes the subject, even when its wording
    # looks like a perfectly ordinary instruction directed to an assistant.
    t = re.sub(
        r"\b(?:why|how|whether|that|if) (?:the )?(?:[\w-]+ ){0,4}"
        r"(?:must|had to|has to|have to|is required to|are required to|can only|should|were told to) "
        r"[^,;.?!\n]{0,110}?\b(?:in|within|using|to) " + _QUANTITY + r"\b", " ", t)
    patterns = (
        rf"\b{_OUTPUT} (?:with )?(?!{_INPUT_VERB}){_FIELD}(?: (?:and|&) {_FIELD})? only(?=\s*(?:[.,;?!]|$|please\b))",
        rf"(?:{_BOUNDARY}|\b{_OUTPUT} (?:with |using |in )?){_QUANTITY}(?=\s*(?:and|plus|with|including|containing)\b)",
        rf"\b(?:yes (?:or|/) no|true or false|{_FIELD}) (?:is|are) all (?:i|we) (?:want|need|asked for)\b",
        rf"\b{_OUTPUT} (?:with |using )?(?:a |one )?(?:single|sole) (?:[\w-]+ ){{0,2}}(?:digit|letter|value|number|symbol|word|line|sentence|code|label|entry|token|character|item|field|name|link|url)\b",
        rf"{_BOUNDARY}(?:top|first|last|bottom) {_COUNT} (?:[\w-]+ ){{1,4}}only(?:\b|$)",
        rf"{_BOUNDARY}(?:{_OUTPUT} (?:with )?)?(?:[\w/-]+ ){{1,7}}(?:and )?nothing (?:else|more)(?=[,.!?]|$)",
        rf"{_BOUNDARY}(?:only|just) {_FIELD} (?:is|are) (?:needed|required|enough|necessary)(?=[,.!?]|$)",
        rf"\b{_OUTPUT} (?:with )?{_FIELD} (?:alone|by itself|on its own|with no (?:explanation|other text|commentary))(?=\s*(?:$|[,.!?]))",
        rf"{_BOUNDARY}(?:keep|limit|restrict) (?:the |your |this )?(?:output|answer|reply|response|summary) (?:to|under|within) (?:only |just )?(?:{_FIELD}|{_QUANTITY})\b",
        rf"{_BOUNDARY}(?:only |just )?{_OUTPUT} (?:the |a )?(?:bare |single |raw )?(?:json|csv|tsv|xml|yaml)(?: (?:object|array|row|line|record))?(?: only)?(?=[.!?,:]|$)",
        rf"{_BOUNDARY}(?:nothing (?:else|more)|no (?:extra |further )?(?:explanation|commentary|preamble|prose|other text|extra text|notes?)|without (?:any )?(?:explanation|commentary))(?=\s*(?:$|[.,;!?]|please\b))",
        r"\b(?:(?:and |with )?nothing (?:else|more)|(?:and |with )no (?:other|extra) (?:text|words?|explanation|commentary|details?))\s*(?:[.,!?]|$)",
        rf"(?<!not )(?<!never )(?<!don't )\b{_OUTPUT} (?:me )?(?:with )?(?:just|only|exactly) (?!{_INPUT_VERB})(?!a? ?(?:detailed|full|thorough|comprehensive|in-depth)\b)",
        rf"{_BOUNDARY}(?:only|just) (?!{_INPUT_VERB})(?:{_FIELD}|‹text›)(?=\s*(?:[.,;?!]|$|please\b|and (?:a |the )?(?:link|source|unit)\b))",
        rf"{_BOUNDARY}(?:{_OUTPUT} (?:with )?)?(?!{_INPUT_VERB}){_FIELD}(?: (?:and|&) {_FIELD})? only(?=\s*(?:[.,;?!]|$|please\b))",
        rf"\b(?:in|within|using|to a maximum of|limit (?:the |your )?(?:reply|response|answer) to) {_QUANTITY}\b(?! (?:long|of|from|on the (?:map|sign|page))\b)",
        rf"{_BOUNDARY}(?:{_OUTPUT} (?:in |with )?)?{_QUANTITY}(?: (?:only|maximum|max|please|or (?:less|fewer)))?(?=\s*(?:[.,;?!]|$))",
        rf"\b{_OUTPUT} (?:with )?(?:(?:a|an) )?{_QUANTITY} (?:answer|response|summary|reply|description|explanation|overview)\b",
        rf"\b(?:keep (?:it|this|your (?:answer|reply|response)) (?:to |under )?|{_OUTPUT} (?:with )?(?:exactly |only )){_QUANTITY}\b",
        rf"\b(?:reply|respond|answer|output|return) (?:in |with |as )?(?:valid |raw |plain )?(?:json|xml|csv|yes or no|true or false|a single (?:word|line|sentence))\b",
        rf"\b(?:reply|respond|answer|return) (?:with )?(?:just |only |exactly )?‹text›(?:\s*(?:or|/)\s*‹text›)?\s*(?:[.!?]|$)",
    )
    return any(re.search(pattern, t) for pattern in patterns)
