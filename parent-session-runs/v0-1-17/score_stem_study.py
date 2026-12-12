"""Paired interval evaluation. Run after prepare_stem_study.py in the study workspace."""
import hashlib
import json
import re
import sys
import zipfile
from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from prepare_stem_study import CLIPS, CORPUS, MIXES, RATE, RECORDS, ROOT, WORK, digest, read
from stem_evidence import candidate, measure
from chord_edits import parse_symbol
from chord_methods import combine_predictions
from engine import _analyze_chords
from voicing import CHORD_INTERVALS

HERE = Path(__file__).resolve().parent
RESULT = HERE / 'accuracy-study.json'
SUPPORTED = {frozenset(v) for v in CHORD_INTERVALS.values()}
GUIDES = {frozenset(CHORD_INTERVALS[k]) for k in ('major','minor','maj7','7','min7','min7b5')}
HARTE = {'':(), 'maj':(0,4,7),'min':(0,3,7),'7':(0,4,7,10),'maj7':(0,4,7,11),
         'min7':(0,3,7,10),'sus2':(0,2,7),'sus4':(0,5,7),'hdim7':(0,3,6,10),
         'maj6':(0,4,7,9),'min6':(0,3,7,9),'dim':(0,3,6),'dim7':(0,3,6,9),
         'aug':(0,4,8),'maj9':(0,4,7,11,2),'min9':(0,3,7,10,2),'9':(0,4,7,10,2),
         'minmaj7':(0,3,7,11),'11':(0,4,7,10,2,5),'min11':(0,3,7,10,2,5)}
RESEARCH = ('ChordFormer','MuQ-BTC','SLASH','Chordino')
VARIANTS = {'bass':(True,False),'guitar':(False,True),'bass_and_guitar':(True,True)}


def degree(token):
    accidental,number = re.fullmatch(r'([b#]*)(\d+)',token).groups()
    return ((0,2,4,5,7,9,11)[(int(number)-1)%7]+accidental.count('#')-accidental.count('b'))%12


@lru_cache(None)
def harte(symbol):
    if symbol in ('N','X'):
        return None
    note,colon,quality = symbol.partition(':')
    root = ('C D EF G A B'.index(note[0])+note.count('#')-note.count('b'))%12
    kind,_,inversion = (quality if colon else 'maj').partition('/')
    name,changes = re.fullmatch(r'(\w*)(?:\(([^)]*)\))?',kind).groups()
    pcs = set(HARTE[name])
    for token in (changes.split(',') if changes else ()):
        if token.startswith('*'):
            pcs.discard(degree(token[1:]))
        else:
            pcs.add(degree(token))
    return root,frozenset(pcs),(root+degree(inversion))%12 if inversion else root


@lru_cache(None)
def product(symbol):
    if symbol=='?':
        return None
    parts = parse_symbol(symbol)
    root = parts['root_pc']
    return root,frozenset(CHORD_INTERVALS[parts['chord_type']]),root if parts['bass_pc'] is None else parts['bass_pc']


def timeline(rows,limit,parse):
    out=[]
    for a,b,symbol in rows:
        a,b = max(0.,a),min(b,limit)
        if b<=a:
            continue
        value=parse(symbol)
        if out and abs(a-out[-1][1])<1e-5 and out[-1][2]==value:
            out[-1]=(out[-1][0],b,value)
        else:
            out.append((a,b,value))
    return out


def compare(reference, baseline, proposal):
    streams=(reference,baseline,proposal)
    starts=[[r[0] for r in rows] for rows in streams]
    cuts=sorted({t for rows in streams for a,b,_ in rows for t in (a,b)})
    counts=Counter()
    for a,b in zip(cuts,cuts[1:]):
        labels=[]
        for rows,index in zip(streams,starts):
            i=bisect_right(index,a)-1
            labels.append(rows[i][2] if i>=0 and a<rows[i][1] else None)
        ref,old,new=labels
        if ref is None:
            continue
        dt=b-a
        counts['tonal_s']+=dt
        counts['root_correct_s']+=dt*bool(new is not None and new[0]==ref[0])
        if ref[1] in SUPPORTED:
            counts['supported_s']+=dt
            counts['exact_s']+=dt*(new==ref)
            counts['gained_s']+=dt*(new==ref and old!=ref)
            counts['lost_s']+=dt*(new!=ref and old==ref)
            counts['changed_s']+=dt*(new!=old)
            counts['bass_correct_s']+=dt*bool(new is not None and new[2]==ref[2])
        if ref[1] not in GUIDES:
            continue
        for name,intervals in (('third',{3,4}),('seventh',{10,11})):
            target=ref[1]&intervals
            if len(target)==1:
                counts[name+'_s']+=dt
                counts[name+'_correct_s']+=dt*bool(new is not None and new[0]==ref[0] and target==new[1]&intervals)
    return counts


def summarize(stats):
    data={k:round(v,4) for k,v in stats.items()}
    for metric,numerator,denominator in (('root','root_correct_s','tonal_s'),('full','exact_s','supported_s'),
                                         ('bass','bass_correct_s','supported_s'),('third','third_correct_s','third_s'),
                                         ('seventh','seventh_correct_s','seventh_s')):
        data[metric+'_pct']=round(100*stats[numerator]/stats[denominator],4) if stats[denominator] else None
    return data


def reference_held(variant, obs, flags):
    return [(a,b,candidate((a,b,v),obs,use_bass=flags[0],use_guitar=flags[1])) for a,b,v in variant]


def observations(track):
    path=WORK/(track+'-observations.npz')
    if path.exists():
        with np.load(path,allow_pickle=False) as cache:
            if str(cache['algorithm'])==digest(HERE/'stem_evidence.py') and str(cache['source'])==digest(WORK/(track+'.json')):
                return cache['t'],cache['b'],cache['g']
    return measure(track)


def fft_rows(track,source,suffix,fixture):
    path=CLIPS/(track+'_'+suffix+'.wav')
    assert digest(path)==fixture['input_wav_sha256'][source]
    pcm,sr=sf.read(path,dtype='float32',always_2d=True)
    assert sr==44100 and len(pcm)==sr*16
    result=_analyze_chords(resample_poly(pcm,1,2,axis=0).astype('float32'),RATE,0,'en',chord_method='fft')
    rows=[(e['start_seconds'],e['end_seconds'],e['symbol']) for e in result['events']]
    assert hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()==fixture['event_sha256']['fft'][source]
    return timeline(rows,16,product)


def main():
    prior=read(RECORDS/'real-summary.json')
    selector=read(RECORDS/'selector-study.json')
    fixtures=read(RECORDS/'guitar-source-study.json')['paired_candidate']['takes']
    counter=defaultdict(lambda:defaultdict(Counter))
    provenance={}
    def record(groups,method,ref,old,new):
        counts=compare(ref,old,new)
        for group in groups:
            counter[group][method].update(counts)
    with zipfile.ZipFile(CORPUS/'annotation.zip') as ann:
        assert digest(CORPUS/'annotation.zip')==prior['reference_file_sha256']['annotation.zip']
        for fixture in fixtures:
            track=fixture['take']
            obs=observations(track)
            meta=read(WORK/(track+'.json'))
            assert meta['source_sha256']==fixture['input_wav_sha256']['controlled_mix']
            provenance[track]=meta
            jam=json.loads(ann.read(track+'.jams'))
            perf=[x for x in jam['annotations'] if x['namespace']=='chord'][1]
            assert 'sheet-informed' in perf['annotation_metadata']['annotation_rules']
            ref=timeline([(e['time'],e['time']+e['duration'],e['value']) for e in perf['data']],16,harte)
            for src,suffix in (('controlled_mix','mix'),('demucs_guitar','guitar')):
                base=fft_rows(track,src,suffix,fixture)
                groups=(src+'_six',src+'_'+track)
                record(groups,'v116_fft',ref,base,base)
                for method,flags in VARIANTS.items():
                    if src=='demucs_guitar' and flags[0]:
                        continue
                    record(groups,method,ref,base,reference_held(base,obs,flags))
    study=ROOT/'work/v116-study'
    ext=ROOT/'work/v116-open'
    prediction_dir=study/('predictions-'+selector['frozen_builtin_candidate'])
    for track in MIXES:
        ref_path=CORPUS/(track+'.json')
        assert digest(ref_path)==prior['reference_file_sha256'][ref_path.name]
        demo=read(ref_path)
        assert demo['audio_offset']==0
        local,mm,fft=[read(d/(track+'.json')) for d in (ext/'predictions',ext/'madmom',prediction_dir)]
        source=prior['per_recording_pcm_sha256'][track]
        assert all(r['pcm_sha256']==source for r in (local,mm,fft))
        meta=read(WORK/(track+'.json'))
        assert meta['source_sha256']==source
        provenance[track]=meta
        duration=local['frames']/RATE
        limit=min(duration,demo['duration'])
        streams={'fft':fft['fft'],'madmom':[(a,min(b,duration),s) for a,b,s in mm['events'] if a<duration],
                 'chordino':local['chordino']}
        rows,trunc=combine_predictions(streams,duration,'chord')
        assert not trunc
        old=timeline([(e['start_seconds'],e['end_seconds'],e['symbol']) for e in rows],limit,product)
        ref=timeline(demo['reference'],limit,harte)
        obs=observations(track)
        groups=('full_mixes',track)
        record(groups,'v116_all_three_chord',ref,old,old)
        for method,flags in VARIANTS.items():
            record(groups,method,ref,old,reference_held(old,obs,flags))
        for system in demo['systems']:
            if system['name'] in RESEARCH:
                record(groups,'public_'+system['name'],ref,old,timeline(system['chords'],limit,harte))
        baseline=summarize(counter[track]['v116_all_three_chord'])
        assert baseline['full_pct']==selector['groups'][track]['all_three']['chord']['exact_correct_pct']
    groups={g:{k:summarize(s) for k,s in v.items()} for g,v in counter.items()}
    output={'schema':'tonematch-stem-evidence-study/v1','baseline_tag':'v0.1.16',
            'source_sha256':{p.name:digest(p) for p in (HERE/'prepare_stem_study.py',HERE/'stem_evidence.py',Path(__file__))},
            'reference_sha256':prior['reference_file_sha256'],'sources':provenance,'groups':groups,
            'protocol':{'baselines':'Full mixes use deployed all-three chord priority. Six controlled mixes and six paired extracted guitar tracks use released FFT, verified against frozen event hashes.',
                        'comparisons':'Each variant retains baseline labels and boundaries unless qualifying acoustic evidence changes an existing label. Public rows instead use each MIREX submission timeline. Per-method gains and losses are seconds relative to the group baseline.',
                        'evidence':'Cached CPU htdemucs_6s bass and guitar estimates. pYIN 35–320 Hz, 5512.5 Hz sample rate, confidence >=0.5. Bass requires a chord tone in at least two thirds of all interval frames. Guitar requires sustained root, third and a single seventh in at least two thirds of frames for a major or minor triad.',
                        'split':'Six GuitarSet takes are development excerpts. Electra Glider is development. Puppet Master was reserved for FFT tuning in v0.1.16 and was previously scored, so it is a known validation recording. Full mixes and controlled mixtures have independent references. The latter contain generated accompaniment and real playing.',
                        'notes':'Published symbols use Harte normalization and canonical semitones. Public outputs were scored, not run on Windows. GuitarSet chord targets describe guitar voicings. Bass and seventh measures are per target pitch or degree; seventh correctness requires the right root.'}}
    RESULT.write_text(json.dumps(output,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
    for g in ('electra_glider','puppet_master','full_mixes','controlled_mix_six','demucs_guitar_six'):
        print(g, {k:(s['full_pct'],s['gained_s'],s['lost_s']) for k,s in groups[g].items()},flush=True)


if __name__=='__main__':
    main()
