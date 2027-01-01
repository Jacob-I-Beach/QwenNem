// Pure renderer from the Asterwick development build. No app access or execution authority.
import {createHash} from 'node:crypto';
const prefix = 'mcp__local_workbench__';
const search = prefix + 'search_sources';
const read = prefix + 'read_source';
const verify = prefix + 'verify_text_file';
const environment = 'studio_environment';
const receiptTypes = new Set([
    search,
    read,
    verify,
    environment,
    'edit',
    'write_file',
]);
const object = (v) => !!v && typeof v === 'object' && !Array.isArray(v);
const natural = (v) => typeof v === 'number' && Number.isSafeInteger(v) && v >= 0;
const digest = (v) => typeof v === 'string' && /^[a-f0-9]{64}$/i.test(v);
function article(value) {
    if (typeof value !== 'string' || !value.startsWith('https://'))
        return false;
    try {
        const url = new URL(value);
        return !!url.hostname && !url.username && !url.password;
    }
    catch {
        return false;
    }
}
function searchState(data) {
    const { status, results, providers } = data;
    if (data['evidence'] !== false || !Array.isArray(results))
        return '';
    if (!results.length &&
        (status === 'already_searched' || status === 'strategy_exhausted'))
        return 'No new search. Use earlier evidence or change the check if a question remains.';
    if (!Array.isArray(providers) ||
        !providers.length ||
        !providers.every((p) => Array.isArray(p) &&
            p.length === 2 &&
            typeof p[0] === 'string' &&
            (natural(p[1]) || p[1] === 'unavailable')))
        return '';
    const responding = providers.filter((p) => natural(p[1])).length;
    if (status === 'providers_unavailable' && !responding && !results.length)
        return 'Search unavailable. Match count unknown. Use a permitted alternative if needed.';
    if (!responding || data['alternatives'] != null)
        return '';
    if ((status === 'weak_matches' || status === 'found') &&
        !providers.some((p) => typeof p[1] === 'number' && p[1] > 0))
        return '';
    if (status === 'no_results' && !results.length)
        return responding < providers.length
            ? 'Partial search. No returned matches from responding sources. Other sources unavailable.'
            : 'Search ran. No returned matches for this query. A broader absence remains unproved.';
    if (status === 'weak_matches' &&
        !results.length &&
        data['quality'] === 'weak')
        return 'Weak matches withheld. This search alone cannot settle the question.';
    if (status === 'found' &&
        data['quality'] !== 'weak' &&
        results.length &&
        results.every((v) => object(v) && article(v['url'])))
        return 'This search returned leads only. Use an actual page read to support any claim about content.';
    return '';
}
function readState(data, args) {
    const requested = data['requested_url'] ?? data['url'];
    if (!article(requested) || !article(args['url']))
        return '';
    const source = new URL(String(requested));
    const input = new URL(String(args['url']));
    source.hash = '';
    input.hash = '';
    if (source.href !== input.href)
        return '';
    const status = data['status'];
    if (!article(data['url']) || typeof status !== 'string')
        return '';
    if ([
        'blocked',
        'empty',
        'rate_limit_hold',
        'unavailable',
        'access_barrier',
    ].includes(status))
        return 'No usable content from this read. It cannot confirm the requested claim.';
    if (status === 'navigation')
        return 'Link inventory only. These destinations have not been read by this call.';
    if (!['passages', 'deep_article', 'rendered', 'opened'].includes(status) ||
        data['coverage'] === 'none' ||
        !['content', 'passages', 'tables'].some((key) => {
            const v = data[key];
            return typeof v === 'string'
                ? !!v.trim()
                : Array.isArray(v) && v.some((t) => typeof t === 'string' && t.trim());
        }))
        return '';
    const total = data['total_blocks'], count = data['returned_blocks'];
    if ((total !== undefined && !natural(total)) ||
        (count !== undefined && (!natural(count) || count === 0)) ||
        (typeof total === 'number' && typeof count === 'number' && count > total) ||
        (data['coverage'] === 'indexed_excerpt' && data['live_fetch'] === true))
        return '';
    if (data['live_fetch'] === false || data['coverage'] === 'indexed_excerpt')
        return 'Stored excerpt. Freshness unconfirmed. Check the applicable version.';
    if (['selected_passages', 'partial_window'].includes(String(data['coverage'])) ||
        (typeof data['total_blocks'] === 'number' &&
            typeof data['returned_blocks'] === 'number' &&
            data['returned_blocks'] < data['total_blocks']))
        return 'Partial read. This evidence covers the version and passages shown. Silence here cannot establish absence.';
    return 'Page observed. Distinguish a proposal, permission and an actual event. An omission leaves a fact unknown.';
}
function fileState(data, args) {
    if (!natural(data['bytes']) ||
        !digest(data['sha256']) ||
        typeof data['path'] !== 'string' ||
        !data['path'])
        return '';
    if (typeof args['path'] !== 'string' || !args['path'])
        return '';
    const shape = (v) => v.replace(/\\/g, '/').replace(/^\.\//, '');
    // Without the trusted workspace root even an absolute suffix can be
    // ambiguous. Do not join a differently spelled target to a receipt.
    if (shape(args['path']) !== shape(data['path']))
        return '';
    const checks = [];
    if (data['contains'] !== undefined) {
        if (typeof data['contains'] !== 'boolean' ||
            typeof args['contains'] !== 'string' ||
            !args['contains'])
            return '';
        checks.push(data['contains'] ? 'Literal present.' : 'Literal missing.');
    }
    if (data['matches_sha256'] !== undefined) {
        if (typeof data['matches_sha256'] !== 'boolean' ||
            !digest(args['expected_sha256']))
            return '';
        if (data['matches_sha256'] !==
            (String(args['expected_sha256']).toLowerCase() ===
                String(data['sha256']).toLowerCase()))
            return '';
        checks.push(data['matches_sha256'] ? 'Digest matches.' : 'Digest mismatch.');
    }
    return [
        ...checks,
        'Read-back only. This check establishes no write or authorship.',
    ].join(' ');
}
// A successful substring check alone is too weak for an exact handoff.
// Scope this result to the literal that was actually checked. An identical
// prior value is not proof that the user asked to retain it.
export function literalWitness(body, args) {
    const value = args['contains'];
    if (typeof value !== 'string' || !value || value.length > 4096 ||
        args['expected_sha256'] || body.length > 65536 || value.includes('\0'))
        return '';
    let data;
    try {
        data = JSON.parse(body);
    }
    catch {
        return '';
    }
    if (!object(data) || data['error'] != null || data['contains'] !== true ||
        data['matches_sha256'] !== undefined || !fileState(data, args))
        return '';
    const literal = Buffer.from(value, 'utf8');
    if (literal.toString('utf8') !== value)
        return '';
    const same = createHash('sha256').update(literal).digest('hex') === String(data['sha256']).toLowerCase();
    const size = Number(data['bytes']);
    if (same && size === literal.length)
        return 'Read-back verified the entire file matches the checked value. If that is the requested content, report it without rewriting. Authorship is unknown.';
    if (!same && size > literal.length)
        return 'The checked text is present within a larger file. Exact byte equality failed. Respect the requested edit scope.';
    return '';
}
function writeState(name, body, args) {
    const target = args['file_path'];
    if (typeof target !== 'string' || !target || /[\r\n]/.test(target))
        return '';
    const receipts = name === 'edit'
        ? [
            'The file: ' + target + ' has been updated.',
            'Created new file: ' + target + ' with provided content.',
        ]
        : [
            'Successfully overwrote file: ' + target + '.',
            'Successfully created and wrote to new file: ' + target + '.',
        ];
    const text = body.trim();
    if (!receipts.some((line) => {
        if (line === text)
            return true;
        if (!text.startsWith(line + ' '))
            return false;
        // Only the standard producer trailer, for the same artifact. A user
        // modification or stale-file recovery has additional, material context.
        const trailer = text.slice(line.length + 1);
        const m = /^This file was automatically recorded as a workspace artifact with workspacePath "([^"\r\n]+)"\. No extra artifact registration step is needed\.$/.exec(trailer);
        if (!m)
            return false;
        const relative = m[1].replace(/\\/g, '/');
        if (relative.split('/').some((x) => !x || x === '.' || x === '..'))
            return false;
        const path = target.replace(/\\/g, '/');
        return path === relative || path.endsWith('/' + relative);
    }))
        return '';
    return 'The tool reported a write. Do not repeat it. Check the result if the task requires independent verification.';
}
// All text emitted by this function comes from the closed vocabulary above.
// It cannot import a path, quote, snippet, credential, or tool instruction.
export function studioObservation(name, body, args, failed, model) {
    if (!receiptTypes.has(name) || !body.trim() || body.length > 65536)
        return '';
    if (failed) {
        if (/\b(?:cancelled|canceled|denied|declined|not authorized|interrupted)\b/i.test(body)) {
            return name === 'write_file' || name === 'edit'
                ? 'Write unconfirmed. Respect a stop or decline. Never retry without resolving status and authority.'
                : '';
        }
        if (name === 'edit' || name === 'write_file')
            return 'Write outcome unknown. Do not retry or claim success. Respect any decline. Establish the state first if permitted.';
        if (name === search)
            return 'Search failed. Match count unknown.';
        return 'No confirmed observation from this call. Its error text cannot establish the requested fact.';
    }
    if (name === 'edit' || name === 'write_file')
        return writeState(name, body, args);
    let data;
    try {
        data = JSON.parse(body);
    }
    catch {
        return '';
    }
    if (!object(data) || data['error'] != null)
        return '';
    switch (name) {
        case search:
            return searchState(data);
        case read:
            return readState(data, args);
        case verify:
            return fileState(data, args);
        case environment:
            if (data['host'] !== 'Asterwick on Windows, Qwen Code runtime' ||
                (model !== undefined && data['model_alias'] !== model) ||
                !object(data['declared']) ||
                typeof data['declared']['search'] !== 'boolean' ||
                Object.values(data['declared']).some((v) => typeof v !== 'boolean') ||
                !object(data['current_engine']) ||
                data['current_engine']['engine'] !== 'RustingStrata' ||
                !natural(data['current_engine']['loaded_positions']) ||
                !object(data['current_engine']['language']) ||
                data['current_engine']['state'] !== 'active')
                return '';
            return 'Configuration observed. Declarations alone cannot prove use. Check separate receipts for execution and results.';
        default:
            return '';
    }
}
