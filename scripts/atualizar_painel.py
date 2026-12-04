import json, os, urllib.request
from pathlib import Path
from datetime import datetime, timezone
from xml.sax.saxutils import escape

def render(values, date):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 250" role="img">', '<rect x="2" y="2" width="716" height="246" rx="8" fill="#171321" stroke="#7955B5" stroke-width="3"/>', '<path d="M18 35V18H35 M685 18H702V35 M18 215V232H35 M685 232H702V215" fill="none" stroke="#A8C69F" stroke-width="4"/>', '<g font-family="monospace" text-anchor="middle">', '<text x="360" y="38" font-size="21" fill="#F0D9AE">PAINEL DE EVOLUÇÃO</text>']
    for i,(label,value) in enumerate(zip(['Repositórios públicos','Contribuições em 12 meses','Estrelas recebidas'],values)):
        x=24+i*226
        svg += [f'<rect x="{x}" y="60" width="220" height="140" fill="#30243D" stroke="#7955B5" stroke-width="2"/>', f'<path d="M{x+110} 72l10 13-10 13-10-13Z" fill="#79D9B3"/>', f'<text x="{x+110}" y="140" font-size="35" fill="#79D9B3">{escape(str(value))}</text>', f'<text x="{x+110}" y="174" font-size="14" fill="#F0D9AE">{label}</text>']
    svg += [f'<text x="360" y="225" font-size="12" fill="#C7B5EF">{escape(date)}</text>', '</g></svg>']
    Path('assets/evolucao/painel.svg').write_text('\n'.join(svg),encoding='utf-8')

def main():
    query = """query($login:String!, $cursor:String) { user(login:$login) { contributionsCollection { contributionCalendar { totalContributions } } repositories(first:100, after:$cursor, ownerAffiliations:[OWNER], privacy:PUBLIC) { totalCount nodes { stargazerCount } pageInfo { hasNextPage endCursor } } } }"""
    cursor=None; stars=0
    while True:
        req=urllib.request.Request('https://api.github.com/graphql', data=json.dumps({'query':query,'variables':{'login':os.environ['GITHUB_REPOSITORY_OWNER'],'cursor':cursor}}).encode(),headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json','User-Agent':'grimorio-stats'})
        with urllib.request.urlopen(req,timeout=30) as response: data=json.load(response)
        if data.get('errors'): raise RuntimeError(data['errors'])
        user=data['data']['user']; repos=user['repositories']; stars+=sum(r['stargazerCount'] for r in repos['nodes'])
        if not repos['pageInfo']['hasNextPage']: break
        cursor=repos['pageInfo']['endCursor']
    render([repos['totalCount'],user['contributionsCollection']['contributionCalendar']['totalContributions'],stars], 'Atualizado em '+datetime.now(timezone.utc).strftime('%d/%m/%Y')+' · UTC')

if __name__=='__main__': main()
