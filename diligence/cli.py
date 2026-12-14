import argparse, json, sys
from .core import build_memo, memo_markdown
def main():
    p=argparse.ArgumentParser(prog='diligence',description='Solana token due-diligence memo agent')
    p.add_argument('mint',help='Solana token mint address')
    p.add_argument('--json',action='store_true',help='output JSON instead of Markdown')
    p.add_argument('--out',help='write memo to file')
    a=p.parse_args()
    try: m=build_memo(a.mint)
    except Exception as e: print(f'Error: {e}',file=sys.stderr); return 2
    out=json.dumps(m,indent=2) if a.json else memo_markdown(m)
    if a.out: open(a.out,'w').write(out); print(f'Wrote {a.out}')
    else: print(out)
    return 0
if __name__=='__main__': raise SystemExit(main())
