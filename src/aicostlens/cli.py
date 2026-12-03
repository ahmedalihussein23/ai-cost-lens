import argparse,json
from pathlib import Path
from .core import calculate

def main():
 p=argparse.ArgumentParser(prog='ai-cost-lens',description='Estimate cost only from usage input and your explicit price sheet.')
 p.add_argument('usage_json'); p.add_argument('prices_json'); a=p.parse_args()
 usage=json.loads(Path(a.usage_json).read_text(encoding='utf-8')); prices=json.loads(Path(a.prices_json).read_text(encoding='utf-8'))
 print(json.dumps(calculate(usage,prices),indent=2))
if __name__=='__main__': main()
