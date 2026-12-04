import os,json,urllib.request
from pathlib import Path
from datetime import datetime,timezone

def render(weeks=None):
    colors=['#30243D','#65488D','#9570C9','#54A88D','#9CF2C5']
    levels={'NONE':0,'FIRST_QUARTILE':1,'SECOND_QUARTILE':2,'THIRD_QUARTILE':3,'FOURTH_QUARTILE':4}
    s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 225" role="img">','<rect x="2" y="2" width="916" height="221" rx="10" fill="#171321" stroke="#7955B5" stroke-width="3"/>','<g font-family="monospace" fill="#F0D9AE" text-anchor="middle"><text x="460" y="29" font-size="20">TRILHA ENCANTADA DE CONTRIBUIÇÕES</text></g>']
    if weeks is None:
        s.append('<text x="460" y="115" text-anchor="middle" font-family="monospace" fill="#C7B5EF">Aguardando primeira atualização automática</text>')
    else:
        for i,w in enumerate(weeks):
            for d in w['contributionDays']:
                x=35+i*16; y=51+d['weekday']*16; c=colors[levels[d['contributionLevel']]]
                s.append(f'<path d="M{x} {y-6}l6 6-6 6-6-6Z" fill="{c}"><title>{d["date"]}: {d["contributionCount"]} contribuições</title></path>')
        s.append('<g transform="translate(35 170)"><animateTransform attributeName="transform" type="translate" values="35 170;865 170;35 170" dur="24s" repeatCount="indefinite"/><g fill="#101018" stroke="#7955B5" stroke-width="1"><path d="M-11 4v-10h4v-5l5 4h5l5-4v5h4v10h-4v4h-5v-4h-6v4h-5v-4z"/><path d="M-11 1h-5v-7h-4" fill="none" stroke-width="3"/></g><path d="M-6 -2h3m6 0h3" stroke="#F4D36D" stroke-width="2"/></g>')
        for i,c in enumerate(colors): s.append(f'<rect x="{420+i*15}" y="191" width="11" height="11" fill="{c}"/>')
        s.append('<g font-family="monospace" font-size="11" fill="#C7B5EF"><text x="380" y="201">Menos</text><text x="500" y="201">Mais</text></g>')
    s.append('</svg>'); p=Path('assets/contribuicoes/trilha.svg'); p.parent.mkdir(parents=True,exist_ok=True); p.write_text('\n'.join(s),encoding='utf-8')

def main():
    query='query($login:String!) { user(login:$login) { contributionsCollection { contributionCalendar { weeks { contributionDays { date weekday contributionCount contributionLevel } } } } } }'
    req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':query,'variables':{'login':os.environ['GITHUB_REPOSITORY_OWNER']}}).encode(),headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json','User-Agent':'grimorio-trilha'})
    with urllib.request.urlopen(req,timeout=30) as r: data=json.load(r)
    if data.get('errors'): raise RuntimeError(data['errors'])
    render(data['data']['user']['contributionsCollection']['contributionCalendar']['weeks'])
if __name__=='__main__': main()
