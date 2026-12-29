"""The circuit pages the tour links to, drawn with the viewer's page as it is now from the runs kept in
`results/traces/cache` (main condition; the kept blueprint replaced by the circuit's as it is now, after checking that
it has the same nodes and sizes), into the folder given. They are put online under `presentation/circuits/`, not
committed here (30 MB, regenerated).

    .venv\\Scripts\\python docs/presentation/circuits.py results/scratch/tour_pages [l65 l75 ...]

A run not kept is made first with `python -m proto.lif.lang view FOLDER --gpu --seed SEED`, whose page of runs is then in the cache.
L65 is run on `lib/map` (what the tour's figures are: fingerprint df2e180fe98f, not L65 as published), from a copy of its
folder made as its sheet says. L19, L20 and L22 are Python circuits: `python -m proto.lif.view.motifs --only and,latch,selector,register,gate --out FILE`,
then `circuits.py OUT --back motifs FILE`.
"""
import glob, gzip, json, sys
from pathlib import Path
from proto.lif.lang.viewer.view import CACHE, draw, expanded_sources
from proto.lif.lang.viewer.graph import statement_graph
from proto.lif.lang.compiler.compile import compile_net
from proto.lif.lang.experiments import ids

id_of = ids.id_of
ids.id_of = lambda folder: 'L65' if Path(folder).name == 'l65' else id_of(folder)  # a copy's folder has no id

BACK = {'l65': 'jetons', 'l74': 'questions', 'l75': 'questions', 'l84': 'regle', 'l104': 'mots', 'l106': 'mots', 'l107': 'mots',
        'l108': 'mots', 'l109': 'mots', 'l114': 'idee', 'l120': 'idee', 'motifs': 'motifs'}  # the tour's page each is reached from


def link_back(page: Path, key: str) -> str:
    text = page.read_text(encoding='utf8')
    at = '<div id="tools">'
    assert text.count(at) == 1
    text = text.replace(at, at + f'<a href="../#{BACK.get(key, "apprendre")}" lang="fr" style="color:inherit;margin-right:12px;white-space:nowrap">Présentation</a>')
    page.write_text(text, encoding='utf8')
    return text


if sys.argv[2:3] == ['--back']:
    link_back(Path(sys.argv[4]), sys.argv[3])
    raise SystemExit
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
L='experiments/lif/'
P={'s01':('s01_one_column_page_s0','experiments/emergent/s01_one_column'),
's03':('2_placed_knowledge_page_s0','experiments/emergent/s03_recruited_tokens/2_placed_knowledge'),
's05':('2_walk_page_s0','experiments/emergent/s05_learned_plan/2_walk'),
's08':('3_agent_page_s140','experiments/emergent/s08_found_situations/3_agent'),
'l65':('l65_page_s0','experiments/scratch_triage/l65'),'l74':('l74_split_store_page_s0_721',L+'10_questions/l74_split_store'),
'l75':('l75_integrated_page_s0_069',L+'10_questions/l75_integrated'),'l84':('2_puzzle_page_s0_2b8',L+'12_rules/l84_seen_puzzle/2_puzzle'),
'l104':('l104_signs_agreed_page',L+'14_communication/l104_signs_agreed'),'l106':('l106_words_taught_page',L+'14_communication/l106_words_taught'),
'l107':('l107_signs_ordered_page',L+'14_communication/l107_signs_ordered'),'l108':('l108_own_turns_page',L+'14_communication/l108_own_turns'),
'l109':('l109_spiking_cochlea_page',L+'14_communication/l109_spiking_cochlea'),'l114':('l114_doubt_kept_page_s0_fae',L+'15_essay/l114_doubt_kept'),
'l120':('l120_needs_compete_page_s0_e61',L+'15_essay/l120_needs_compete')}
root=Path.cwd().as_posix()+'/'
for k in sys.argv[2:] or P:
    stem,folder=P[k]; f,=glob.glob(str(CACHE/(stem+'*.json.gz')))
    d=json.load(gzip.open(f,'rt',encoding='utf8')); first=d['runs'][0]['name'].split(' · ')[0]
    runs=[r for r in d['runs'] if r['name'].split(' · ')[0]==first]
    _,net,logic=compile_net(folder,first); g=json.loads(json.dumps(statement_graph(net,logic),default=str))
    for r in runs:
        assert [(n['id'], n.get('size')) for n in g['nodes']] == [(n['id'], n.get('size')) for n in r['blueprint']['nodes']], k
        r['blueprint']=g; r['summary']=r['summary'].replace(root,'')
    src=expanded_sources(Path(folder))
    draw(Path(folder),runs,src,140 if k=='s08' else 0,out/f'{k}.html','first 250 s of the life' if k=='s08' else '')
    t=link_back(out/f'{k}.html',k); print(k,first,len(runs),len(t)//1024,'kB','paths:',t.count('D:/dev'),t.count('D:\\\\dev'),t.count('ducat'),flush=True)
