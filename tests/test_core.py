import sys; sys.path.insert(0,'.')
from diligence.core import score_memo, parse_mint_account, MINT_RE
def base(**kw):
 m={'rpc':{'mint_authority':None,'freeze_authority':None,'extensions':[],'program':'Tokenkeg','is_initialized':True},
    'coingecko':{'holders':[{'percentage':'5'}]*10,'pools':[{'reserve_usd':100000,'pool_created_at':'2020-01-01T00:00:00Z'}]*3,
                 'total_reserve_usd':300000,'fdv_usd':1000000,'price_usd':1},'mismatches':[]}
 for k,v in kw.items(): m[k].update(v)
 return m
def test_clean_lower():
 s,v,f=score_memo(base()); assert s<20 and 'LOWER' in v
def test_live_authorities_avoid():
 s,v,f=score_memo(base(rpc={'mint_authority':'X','freeze_authority':'Y'})); assert 'AVOID' in v and s>=55
def test_no_pool():
 s,v,f=score_memo(base(coingecko={'pools':[]})); assert 'UNTRADEABLE' in v
def test_mint_re():
 assert MINT_RE.match('DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263')
 assert not MINT_RE.match('not a mint!!')
def test_parse():
 a={'context':{'slot':7},'value':{'owner':'TokenzQd','data':{'parsed':{'info':{'mintAuthority':None,'freezeAuthority':'F','decimals':6,'supply':'10','extensions':[{'extension':'permanentDelegate'}]}}}}}
 o=parse_mint_account(a); assert o['freeze_authority']=='F' and o['extensions']==['permanentDelegate'] and o['slot']==7
