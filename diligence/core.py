"""Diligence core: CoinGecko onchain data + independent Solana RPC cross-check.

Deterministic risk rules. No LLM invents numbers. Every figure carries source.
"""
from __future__ import annotations
import json, os, re, time, urllib.request, urllib.error
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone

MINT_RE = re.compile(r'^[1-9A-HJ-NP-Za-km-z]{32,44}$')

def load_env(path=".env"):
    if os.path.exists(path):
        for line in open(path):
            line=line.strip()
            if line and not line.startswith('#') and '=' in line:
                k,v=line.split('=',1); os.environ.setdefault(k.strip(),v.strip())

def _get(url, headers=None, data=None, timeout=25):
    req=urllib.request.Request(url, headers=headers or {}, data=data)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)

class CoinGecko:
    def __init__(self, key=None, plan=None):
        load_env()
        self.key=key or os.environ.get('COINGECKO_API_KEY','')
        self.plan=(plan or os.environ.get('COINGECKO_PLAN','analyst')).lower()
        if self.plan=='demo':
            self.base='https://api.coingecko.com/api/v3'; self.hdr={'x-cg-demo-api-key':self.key}
        else:
            self.base='https://pro-api.coingecko.com/api/v3'; self.hdr={'x-cg-pro-api-key':self.key}
        self.calls=[]
    def get(self, path):
        t=datetime.now(timezone.utc).isoformat()
        try:
            d=_get(self.base+path, {**self.hdr,'accept':'application/json'})
            self.calls.append({'path':path,'at':t,'ok':True}); return d
        except Exception as e:
            self.calls.append({'path':path,'at':t,'ok':False,'error':str(getattr(e,'code',e))}); return None
    def token(self,mint): return self.get(f'/onchain/networks/solana/tokens/{mint}')
    def token_info(self,mint): return self.get(f'/onchain/networks/solana/tokens/{mint}/info')
    def pools(self,mint): return self.get(f'/onchain/networks/solana/tokens/{mint}/pools?page=1')
    def top_holders(self,mint): return self.get(f'/onchain/networks/solana/tokens/{mint}/top_holders')

class SolanaRPC:
    def __init__(self, url=None):
        load_env(); self.url=url or os.environ.get('SOLANA_RPC_URL','https://api.mainnet-beta.solana.com')
        self.calls=[]
    def call(self, method, params):
        body=json.dumps({'jsonrpc':'2.0','id':1,'method':method,'params':params}).encode()
        t=datetime.now(timezone.utc).isoformat()
        for attempt in range(3):
         try:
            d=_get(self.url, {'Content-Type':'application/json'}, body); break
         except Exception:
            if attempt==2:
                self.calls.append({'method':method,'at':t,'ok':False}); return None
            time.sleep(1)
        try:
            self.calls.append({'method':method,'at':t,'ok':'result' in d}); return d.get('result')
        except Exception as e:
            self.calls.append({'method':method,'at':t,'ok':False,'error':str(e)}); return None
    def mint_account(self,mint):
        return self.call('getAccountInfo',[mint,{'encoding':'jsonParsed','commitment':'confirmed'}])
    def supply(self,mint): return self.call('getTokenSupply',[mint,{'commitment':'confirmed'}])
    def largest(self,mint): return self.call('getTokenLargestAccounts',[mint,{'commitment':'confirmed'}])

def fnum(x):
    try: return float(x)
    except: return None

def parse_mint_account(acct):
    """Extract authority + Token-2022 extensions from jsonParsed mint account."""
    out={'mint_authority':None,'freeze_authority':None,'decimals':None,'supply_raw':None,
         'program':None,'extensions':[],'is_initialized':None,'slot':None}
    if not acct: return out
    out['slot']=(acct.get('context') or {}).get('slot')
    v=acct.get('value') or {}
    out['program']=v.get('owner')
    info=((v.get('data') or {}).get('parsed') or {}).get('info') or {}
    out['mint_authority']=info.get('mintAuthority')
    out['freeze_authority']=info.get('freezeAuthority')
    out['decimals']=info.get('decimals'); out['supply_raw']=info.get('supply')
    out['is_initialized']=info.get('isInitialized')
    for ext in info.get('extensions') or []:
        if isinstance(ext,dict): out['extensions'].append(ext.get('extension') or str(ext)[:60])
    return out

@dataclass
class Finding:
    rule:str; points:int; detail:str; source:str

def score_memo(m):
    """Deterministic additive risk score 0-100. Returns (score, verdict, findings)."""
    findings=[]; score=0
    def add(rule,pts,detail,source):
        nonlocal score; score+=pts; findings.append(Finding(rule,pts,detail,source))
    rpc=m['rpc']; cg=m['coingecko']
    if not rpc.get('program'): add('rpc_unverified',15,'Solana RPC mint account could not be read — authorities unverified, treated as risk.','Solana RPC getAccountInfo')
    if rpc['mint_authority']: add('mint_authority_live',30,f"Mint authority is live: {rpc['mint_authority']} — supply can be inflated at will.",'Solana RPC getAccountInfo')
    if rpc['freeze_authority']: add('freeze_authority_live',25,f"Freeze authority is live: {rpc['freeze_authority']} — holder accounts can be frozen.",'Solana RPC getAccountInfo')
    exts=[str(e).lower() for e in rpc['extensions']]
    if any('permanentdelegate' in e.replace('_','') for e in exts): add('permanent_delegate',30,'Token-2022 permanent delegate present — can move/burn holder tokens.','Solana RPC extensions')
    if any('nontransferable' in e.replace('_','') for e in exts): add('non_transferable',40,'Non-transferable token — cannot be sold/transferred.','Solana RPC extensions')
    if any('transferhook' in e.replace('_','') for e in exts): add('transfer_hook',15,'Token-2022 transfer hook present — arbitrary code on transfer.','Solana RPC extensions')
    if any('transferfee' in e.replace('_','') for e in exts): add('transfer_fee',10,'Token-2022 transfer fee present — fee can be raised.','Solana RPC extensions')
    if any('defaultaccountstate' in e.replace('_','') for e in exts): add('default_frozen',15,'Default account state extension present — new accounts may start frozen.','Solana RPC extensions')
    if rpc['program'] and 'TokenzQd' in str(rpc['program']) and not rpc['extensions']:
        add('extensions_unevaluated',10,'Token-2022 mint but no extensions parsed — treated as unknown, not clean.','Solana RPC getAccountInfo')
    holders=cg.get('holders') or []
    if not holders: add('holders_missing',10,'No top-holder data returned — concentration unknown.','CoinGecko top_holders')
    else:
        pcts=[fnum(h.get('percentage')) or 0 for h in holders[:10]]
        if pcts and pcts[0]>20: add('top1_concentration',20,f"Top holder controls {pcts[0]:.1f}% of supply.",'CoinGecko top_holders')
        elif pcts and pcts[0]>10: add('top1_concentration',10,f"Top holder controls {pcts[0]:.1f}% of supply.",'CoinGecko top_holders')
        top10=sum(pcts)
        if top10>50: add('top10_concentration',20,f"Top 10 holders control {top10:.1f}% of supply.",'CoinGecko top_holders')
        elif top10>35: add('top10_concentration',10,f"Top 10 holders control {top10:.1f}% of supply.",'CoinGecko top_holders')
    pools=cg.get('pools') or []
    liq=cg.get('total_reserve_usd'); fdv=cg.get('fdv_usd')
    if not pools: add('no_pool',40,'No Solana liquidity pool found — untradeable / insufficient data.','CoinGecko pools')
    else:
        if len(pools)==1: add('single_pool',10,'Only one liquidity pool found.','CoinGecko pools')
        reserves=[p.get('reserve_usd') or 0 for p in pools]
        total_res=sum(reserves)
        if total_res and total_res<10000: add('micro_liquidity',25,f'Total pool reserve is only ${total_res:,.0f} — a small sell can crater price.','CoinGecko pools')
        elif total_res and total_res<50000: add('micro_liquidity',15,f'Total pool reserve is only ${total_res:,.0f}.','CoinGecko pools')
        if liq is not None and fdv:
            ratio=liq/fdv*100
            if ratio<2: add('thin_liquidity',20,f"Liquidity is {ratio:.2f}% of FDV — thin exit.",'CoinGecko token+pools')
            elif ratio<5: add('thin_liquidity',10,f"Liquidity is {ratio:.2f}% of FDV.",'CoinGecko token+pools')
        ages=[p.get('pool_created_at') for p in pools if p.get('pool_created_at')]
        if ages:
            try:
                oldest=min(datetime.fromisoformat(a.replace('Z','+00:00')) for a in ages)
                if (datetime.now(timezone.utc)-oldest).total_seconds()<86400:
                    add('young_pool',10,'Oldest pool is under 24h old.','CoinGecko pools')
            except: pass
    for mm in m.get('mismatches') or []:
        add('source_mismatch',15,mm,'CoinGecko vs Solana RPC')
    if cg.get('price_usd') is None: add('price_missing',10,'No price returned by CoinGecko onchain.','CoinGecko token')
    score=min(score,100)
    # hard gates
    if not rpc.get('program') or rpc.get('is_initialized') is not True:
        verdict='INSUFFICIENT DATA — mint account unverified'
    elif rpc['mint_authority'] and rpc['freeze_authority']:
        verdict='AVOID — live mint + freeze authority'
    elif any('permanentdelegate' in str(e).lower().replace('_','') for e in rpc['extensions']):
        verdict='AVOID — permanent delegate'
    elif not pools:
        verdict='UNTRADEABLE / INSUFFICIENT DATA'
    elif score>=70: verdict='AVOID'
    elif score>=45: verdict='HIGH RISK'
    elif score>=20: verdict='MODERATE RISK'
    else: verdict='LOWER RISK (not "safe")'
    return score, verdict, [asdict(x) for x in findings]

def build_memo(mint, cg=None, rpc=None):
    if not MINT_RE.match(mint or ''): raise ValueError('Not a valid Solana mint address (base58, 32-44 chars)')
    cg=cg or CoinGecko(); rpc=rpc or SolanaRPC()
    started=datetime.now(timezone.utc).isoformat()
    tok=cg.token(mint); info=cg.token_info(mint); pools_d=cg.pools(mint); holders_d=cg.top_holders(mint)
    acct=rpc.mint_account(mint); supply=rpc.supply(mint); largest=rpc.largest(mint)
    ta=((tok or {}).get('data') or {}).get('attributes') or {}
    ia=((info or {}).get('data') or {}).get('attributes') or {}
    pools=[p.get('attributes') or {} for p in ((pools_d or {}).get('data') or [])]
    holders=(((holders_d or {}).get('data') or {}).get('attributes') or {}).get('holders') or []
    rpc_parsed=parse_mint_account(acct)
    cg_supply=fnum(ta.get('normalized_total_supply'))
    rpc_supply=None
    if supply and supply.get('value'): rpc_supply=fnum(supply['value'].get('uiAmountString') or supply['value'].get('uiAmount'))
    mismatches=[]
    if cg_supply and rpc_supply and abs(cg_supply-rpc_supply)/max(rpc_supply,1)>0.01:
        mismatches.append(f"Supply mismatch: CoinGecko {cg_supply:,.2f} vs RPC {rpc_supply:,.2f} (>1% apart).")
    memo={
      'mint':mint,'generated_at':started,
      'name':ia.get('name') or ta.get('name'),'symbol':ia.get('symbol') or ta.get('symbol'),
      'coingecko_coin_id':ia.get('coingecko_coin_id') or ta.get('coingecko_coin_id'),
      'description':(ia.get('description') or '')[:600],
      'coingecko':{
        'price_usd':fnum(ta.get('price_usd')),'fdv_usd':fnum(ta.get('fdv_usd')),
        'total_reserve_usd':fnum(ta.get('total_reserve_in_usd')),
        'normalized_total_supply':cg_supply,'decimals':ta.get('decimals'),
        'pools':[{'name':p.get('name'),'address':p.get('address'),'reserve_usd':fnum(p.get('reserve_in_usd')),
                  'volume_h24_usd':fnum((p.get('volume_usd') or {}).get('h24')),
                  'price_change_h24':fnum((p.get('price_change_percentage') or {}).get('h24')),
                  'pool_created_at':p.get('pool_created_at')} for p in pools[:10]],
        'holders':holders[:10],
        'holders_updated_at':(((holders_d or {}).get('data') or {}).get('attributes') or {}).get('last_updated_at'),
      },
      'rpc':{**rpc_parsed,'supply_ui':rpc_supply,
             'largest_accounts':[{'address':a.get('address'),'ui_amount':a.get('uiAmountString')} for a in ((largest or {}).get('value') or [])[:5]]},
      'mismatches':mismatches,
      'provenance':{'coingecko_calls':cg.calls,'rpc_calls':rpc.calls,
        'attribution':'Market & onchain data by CoinGecko API. Authority/supply verified independently via Solana RPC.'},
      'disclaimer':'LP lock/burn not checked. Revoked authorities and a low score do NOT make a token safe. Sellability was not simulated. This is research tooling, not financial advice.',
    }
    s,v,f=score_memo(memo); memo['risk_score']=s; memo['verdict']=v; memo['findings']=f
    memo['top_risks']=[x['detail'] for x in sorted(f,key=lambda y:-y['points'])[:3]]
    return memo

def fmt_usd(x):
    if x is None: return 'n/a'
    if abs(x)>=1e9: return f"${x/1e9:.2f}B"
    if abs(x)>=1e6: return f"${x/1e6:.2f}M"
    if abs(x)>=1e3: return f"${x/1e3:.1f}K"
    if abs(x)>=1: return f"${x:,.2f}"
    return f"${x:.3g}"

def memo_markdown(m):
    cg=m['coingecko']; rpc=m['rpc']
    lines=[f"# Diligence memo — {m['name'] or 'Unknown'} ({m['symbol'] or '?'})",'',
      f"**Mint:** `{m['mint']}`  ",f"**Generated:** {m['generated_at']}  ",
      f"**Verdict:** {m['verdict']}  ",f"**Risk score:** {m['risk_score']}/100 (deterministic rules, breakdown below)",'',
      '## Top risks']
    lines += [f"- {r}" for r in m['top_risks']] or ['- No rule triggered. That is not a safety guarantee.']
    lines += ['','## Market (CoinGecko onchain, Solana)',
      f"- Price: {fmt_usd(cg['price_usd'])} · FDV: {fmt_usd(cg['fdv_usd'])} · Total reserve/liquidity: {fmt_usd(cg['total_reserve_usd'])}",
      f"- Pools found: {len(cg['pools'])}"]
    for p in cg['pools'][:5]:
        lines.append(f"  - {p['name']} — reserve {fmt_usd(p['reserve_usd'])}, 24h vol {fmt_usd(p['volume_h24_usd'])}, 24h {p['price_change_h24']}%, created {p['pool_created_at']}")
    lines += ['','## Holders (CoinGecko top holders)']
    for h in cg['holders'][:5]:
        lines.append(f"- #{h.get('rank')} `{h.get('address')}` — {h.get('percentage')}% ({fmt_usd(fnum(h.get('value')))})")
    lines += ['','## On-chain verification (Solana RPC, independent)',
      f"- Mint authority: {rpc['mint_authority'] or ('REVOKED (null)' if rpc.get('program') else 'UNKNOWN — RPC unverified')}",
      f"- Freeze authority: {rpc['freeze_authority'] or ('REVOKED (null)' if rpc.get('program') else 'UNKNOWN — RPC unverified')}",
      f"- Supply (RPC): {rpc['supply_ui']} · Supply (CoinGecko): {cg['normalized_total_supply']}",
      f"- Program: {rpc['program']} · Extensions: {rpc['extensions'] or 'none parsed'} · Slot: {rpc['slot']}",
      f"- Mismatches: {m['mismatches'] or 'none'}",
      '','## Score breakdown']
    lines += [f"- +{f['points']} {f['rule']}: {f['detail']} [{f['source']}]" for f in m['findings']] or ['- No points.']
    lines += ['','---',m['provenance']['attribution'],'',f"_{m['disclaimer']}_"]
    return '\n'.join(lines)
