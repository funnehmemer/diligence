"""Zero-dependency web UI: python -m diligence.web  -> http://localhost:8765"""
import html, json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from .core import build_memo, memo_markdown, fmt_usd

PAGE="""<!doctype html><html><head><meta charset=utf-8><title>Diligence — Solana token memos, verified on-chain</title>
<style>body{font-family:system-ui;max-width:880px;margin:40px auto;padding:0 20px;background:#0b0f14;color:#e6edf3}
input{width:70%;padding:12px;border-radius:8px;border:1px solid #30363d;background:#161b22;color:#fff}
button{padding:12px 20px;border-radius:8px;border:0;background:#14f195;font-weight:700;cursor:pointer}
.card{background:#161b22;border:1px solid #30363d;border-radius:12px;padding:20px;margin:16px 0}
.verdict{font-size:28px;font-weight:800}.score{font-size:48px;font-weight:900;color:#14f195}
small{color:#8b949e}code{color:#79c0ff;word-break:break-all}li{margin:6px 0}</style></head><body>
<h1>🔍 Diligence</h1><p>Don't trust the memo. Every number is checked against the chain.<br>
<small>CoinGecko onchain data × independent Solana RPC verification. No wallet. No funds.</small></p>
<form method=get action=/memo><input name=mint placeholder="Paste a Solana token mint address" value="{mint}">
<button>Run diligence</button></form>
<p><small>Try: BONK <code>DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263</code></small></p>
{body}<footer><small>Market &amp; onchain data by CoinGecko API. Authority/supply verified via Solana RPC. Not financial advice.</small></footer>
</body></html>"""

def render(m):
    cg=m['coingecko']; rpc=m['rpc']
    risks=''.join(f"<li>{html.escape(r)}</li>" for r in m['top_risks']) or '<li>No rule triggered — not a safety guarantee.</li>'
    findings=''.join(f"<li>+{f['points']} <b>{html.escape(f['rule'])}</b>: {html.escape(f['detail'])} <small>[{html.escape(f['source'])}]</small></li>" for f in m['findings'])
    pools=''.join(f"<li>{html.escape(str(p['name']))} — reserve {fmt_usd(p['reserve_usd'])}, 24h vol {fmt_usd(p['volume_h24_usd'])}</li>" for p in cg['pools'][:5])
    holders=''.join(f"<li>#{h.get('rank')} <code>{html.escape(str(h.get('address')))}</code> — {h.get('percentage')}%</li>" for h in cg['holders'][:5])
    return f"""<div class=card><div class=verdict>{html.escape(str(m['name']))} ({html.escape(str(m['symbol']))})</div>
<p><code>{m['mint']}</code></p><div class=score>{m['risk_score']}/100</div><div class=verdict>{html.escape(m['verdict'])}</div>
<h3>Top risks</h3><ul>{risks}</ul></div>
<div class=card><h3>Market — CoinGecko onchain (Solana)</h3>
<p>Price {fmt_usd(cg['price_usd'])} · FDV {fmt_usd(cg['fdv_usd'])} · Liquidity {fmt_usd(cg['total_reserve_usd'])}</p><ul>{pools}</ul>
<h3>Top holders</h3><ul>{holders}</ul></div>
<div class=card><h3>On-chain verification — Solana RPC</h3>
<p>Mint authority: <b>{html.escape(str(rpc['mint_authority'] or ('REVOKED' if rpc.get('program') else 'UNKNOWN')))}</b><br>
Freeze authority: <b>{html.escape(str(rpc['freeze_authority'] or ('REVOKED' if rpc.get('program') else 'UNKNOWN')))}</b><br>
Supply RPC {rpc['supply_ui']} vs CoinGecko {cg['normalized_total_supply']}<br>
Slot {rpc['slot']} · Extensions {html.escape(str(rpc['extensions']))}<br>
Mismatches: {html.escape(str(m['mismatches'] or 'none'))}</p>
<h3>Score breakdown</h3><ul>{findings}</ul><p><small>{html.escape(m['disclaimer'])}</small></p></div>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u=urlparse(self.path); q=parse_qs(u.query); mint=(q.get('mint') or [''])[0].strip()
        body=''
        if u.path=='/memo' and mint:
            try: body=render(build_memo(mint))
            except Exception as e: body=f"<div class=card>Error: {html.escape(str(e))}</div>"
        data=PAGE.format(mint=html.escape(mint),body=body).encode()
        self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
    def log_message(self,*a): pass

def main(port=8765):
    print(f'Diligence web UI: http://localhost:{port}')
    HTTPServer(('127.0.0.1',port),H).serve_forever()
if __name__=='__main__': main()
