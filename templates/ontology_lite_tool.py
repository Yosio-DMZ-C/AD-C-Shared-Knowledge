#!/usr/bin/env python3
"""AD&C Ontology-lite tool: check semantics and stage conservative conversions.

Python 3.10+, standard library. No network, no automatic changes to the source KB.
Usage:
  python ontology_lite_tool.py check-model --model ontology_lite.json
  python ontology_lite_tool.py audit exported_kb --model ontology_lite.json
  python ontology_lite_tool.py plan exported_kb --model ontology_lite.json
  python ontology_lite_tool.py convert exported_kb --model ontology_lite.json --output staging
  python ontology_lite_tool.py --self-test

Only explicit semantic fields can turn legacy DONE into DONE_C. Runtime status
fields are protected and never converted. Model is a TEST model, not a policy.
"""
from __future__ import annotations
import argparse
import csv
import io
import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

SUPPORTED={'.md','.txt','.json','.csv'}
CONCEPT_FIELDS={'concept_id','semantic_id','概念ID'}
STATUS_FIELDS={'status','status_code','job_status','state','状態','ステータス','queue_status'}
LEGACY='DONE'; MACHINE='DONE_C'; HUMAN='完了_C'
TOKEN=re.compile(r'(?<![A-Za-z0-9_])DONE(?:_C)?(?![A-Za-z0-9_])|完了_C')
# Textual assignments on dedicated lines only. Avoid headings, prose, code, generic status fields.
MD_ASSIGN=re.compile(r'(?im)^(\s*(?:CONCEPT_ID|SEMANTIC_ID|concept_id|semantic_id|概念ID)\s*[:=]\s*["\']?)DONE(["\']?\s*(?:#.*)?$)')
# JSON: no parse-and-reserialize, so the user's formatting and other keys survive.
JSON_ASSIGN=re.compile(r'("(?:concept_id|semantic_id|概念ID)"\s*:\s*")DONE(")')
JSON_STATUS_BAD=re.compile(r'"(?:status|status_code|job_status|state|状態|ステータス|queue_status)"\s*:\s*"DONE_C"',re.I)
MD_STATUS_BAD=re.compile(r'(?im)^\s*(?:status|status_code|job_status|state|状態|ステータス|queue_status)\s*[:=]\s*["\']?DONE_C["\']?\s*(?:#.*)?$')


def load_model(path: Path)->dict[str,Any]:
    data=json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(data,dict) or not isinstance(data.get('concepts'),list):
        raise ValueError('invalid ontology model')
    return data


def validate_model(data:dict[str,Any])->list[str]:
    problems=[]
    concepts=data.get('concepts',[])
    ids=[c.get('id') for c in concepts if isinstance(c,dict)]
    if len(set(ids))!=len(concepts): problems.append('duplicate or invalid concept ids')
    for c in concepts:
        if not isinstance(c,dict): continue
        if c.get('id')=='adnc:completion':
            if (c.get('machine_id'),c.get('display_label'))!=(MACHINE,HUMAN):
                problems.append('adnc:completion must use DONE_C/完了_C as concept labels')
            if LEGACY not in c.get('legacy_runtime_tokens',[]):
                problems.append('legacy DONE runtime status must be preserved')
            if c.get('machine_id') in c.get('legacy_runtime_tokens',[]):
                problems.append('semantic id cannot be a runtime status alias')
    for rel in data.get('relations',[]):
        if rel.get('subject') not in ids: problems.append('orphan relation source')
        obj=rel.get('object','')
        if obj.startswith('adnc:') and obj not in ids:problems.append('orphan relation target')
    if not data.get('stage','').startswith('EXPERIMENT'):
        problems.append('this pilot must remain experimental')
    return problems


def files_in(path:Path)->list[Path]:
    if path.is_file():
        return [path] if path.suffix.lower() in SUPPORTED else []
    if not path.is_dir(): raise FileNotFoundError(str(path))
    return sorted(p for p in path.rglob('*') if p.is_file() and p.suffix.lower() in SUPPORTED
                  and not any(x in {'.git','__pycache__','.venv','node_modules'} for x in p.parts))


def split_fences_for_markdown(text:str)->list[tuple[str,bool]]:
    """Return full lines and whether they belong to fenced code (for safe edits)."""
    parts=[]; fenced=False; fence_char=''; fence_len=0
    for line in text.splitlines(keepends=True):
        m=re.match(r'^\s{0,3}(`{3,}|~{3,})',line)
        if m:
            token=m.group(1)
            if not fenced:
                fenced=True;fence_char=token[0];fence_len=len(token)
            elif token[0]==fence_char and len(token)>=fence_len:
                parts.append((line,True));fenced=False;continue
        parts.append((line,fenced))
    return parts


def preserve_newline(text:str)->str:
    return '\r\n' if '\r\n' in text else '\n'


def csv_cells_with_spans(text:str)->list[list[tuple[str,int,int]]]:
    """Read RFC-style comma CSV while retaining each cell's source offsets.

    Offsets allow replacement only in the designated ID cell, preserving all
    other quotes, whitespace, CRLF and original formatting byte-for-byte.
    Refuse unexpected dialect or malformed quoting rather than rewrite it.
    """
    rows=[];row=[];i=0;n=len(text)
    while i<n:
        if text[i] in '\r\n' and not row:
            rows.append([])  # preserve an empty physical CSV record
            i+=2 if text[i:i+2]=='\r\n' else 1
            continue
        if text[i]=='"':
            i+=1;start=i
            while i<n:
                if text[i]=='"':
                    if i+1<n and text[i+1]=='"':i+=2;continue
                    end=i;i+=1;break
                i+=1
            else:raise ValueError('unclosed quoted CSV cell')
            if i<n and text[i] not in ',\r\n':
                raise ValueError('unsupported CSV dialect following quoted cell')
            value=text[start:end].replace('""','"')
        else:
            start=i
            while i<n and text[i] not in ',\r\n':
                if text[i]=='"':raise ValueError('unexpected CSV quote in unquoted cell')
                i+=1
            end=i;value=text[start:end]
        row.append((value,start,end))
        if i<n and text[i]==',':
            i+=1
            if i==n:row.append(('',i,i));rows.append(row);break
            continue
        if i<n and text[i] in '\r\n':
            if text[i]=='\r' and i+1<n and text[i+1]=='\n':i+=2
            else:i+=1
        rows.append(row);row=[]
    # Double-check the offsets against Python's CSV parser; refuse ambiguity.
    canonical=list(csv.reader(io.StringIO(text,newline=''),strict=True))
    if [[v for v,_,_ in r] for r in rows]!=canonical:
        raise ValueError('CSV offsets and parser disagree; needs manual review')
    return rows


def convert_csv(text:str)->tuple[str,list[dict[str,str]]]:
    rows=csv_cells_with_spans(text)
    if not rows:return text,[]
    header=[v for v,_,_ in rows[0]]
    target_indices=[i for i,name in enumerate(header) if name.strip() in CONCEPT_FIELDS]
    if not target_indices:return text,[]
    changes=[];replacements=[]
    for rownum,row in enumerate(rows[1:],start=2):
        for idx in target_indices:
            if idx<len(row) and row[idx][0]==LEGACY:
                _,start,end=row[idx]
                # A plain or quoted DONE cell is an exact 4-byte token.
                if text[start:end]!=LEGACY:raise ValueError('unsupported CSV concept encoding')
                changes.append({'line':str(text.count('\n',0,start)+1),
                                'field':header[idx],'from':LEGACY,'to':MACHINE})
                replacements.append((start,end))
    if not changes:return text,[]
    result=text
    for start,end in reversed(replacements):result=result[:start]+MACHINE+result[end:]
    return result,changes


def change_one(path:Path,text:str)->tuple[str,list[dict[str,str]]]:
    changes=[]
    suffix=path.suffix.lower()
    if suffix=='.csv':return convert_csv(text)
    if suffix=='.json':
        # Refuse invalid data instead of corrupting JSON or silently reformatting it.
        json.loads(text)
        def edit_json(m:re.Match[str])->str:
            changes.append({'line':str(text.count('\n',0,m.start())+1), 'field':'explicit concept id', 'from':LEGACY,'to':MACHINE})
            return m.group(1)+MACHINE+m.group(2)
        updated=JSON_ASSIGN.sub(edit_json,text)
        if changes:json.loads(updated)
        return updated,changes
    lines=split_fences_for_markdown(text) if suffix=='.md' else [(line,False) for line in text.splitlines(keepends=True)]
    updated_lines=[]
    for line_num,(line,in_fence) in enumerate(lines,start=1):
        if in_fence:
            updated_lines.append(line);continue
        def edit_text(m:re.Match[str])->str:
            changes.append({'line':str(line_num), 'field':'explicit concept id', 'from':LEGACY,'to':MACHINE})
            return m.group(1)+MACHINE+m.group(2)
        updated_lines.append(MD_ASSIGN.sub(edit_text,line.rstrip('\r\n'))+line[len(line.rstrip('\r\n')):])
    return ''.join(updated_lines),changes


def audit_one(path:Path,text:str)->dict[str,Any]:
    _,changes=change_one(path,text)
    statuses=[];illegal=[]
    suffix=path.suffix.lower()
    if suffix=='.csv':
        rows=list(csv.reader(io.StringIO(text,newline=''),strict=True))
        if rows:
            status_idxs=[idx for idx,key in enumerate(rows[0]) if key.strip().lower() in STATUS_FIELDS]
            for row_number,row in enumerate(rows[1:],start=2):
                if any(idx<len(row) and row[idx]==LEGACY for idx in status_idxs):statuses.append(row_number)
                if any(idx<len(row) and row[idx]==MACHINE for idx in status_idxs):illegal.append(row_number)
    elif suffix=='.json':
        # Operate on the whole text: valid JSON can break key/value across lines.
        for m in re.finditer(r'"(?:status|status_code|job_status|state|状態|ステータス|queue_status)"\s*:\s*"DONE"',text,re.I):
            statuses.append(text.count('\n',0,m.start())+1)
        for m in JSON_STATUS_BAD.finditer(text):
            illegal.append(text.count('\n',0,m.start())+1)
    else:
        lines=(split_fences_for_markdown(text) if suffix=='.md' else
               [(line,False) for line in text.splitlines(keepends=True)])
        for i,(line,in_fence) in enumerate(lines,start=1):
            if in_fence:continue
            if re.search(r'(?i)^\s*(?:status|status_code|job_status|state|状態|ステータス|queue_status)\s*[:=]\s*["\']?DONE["\']?\s*(?:#.*)?$',line.rstrip('\r\n')):
                statuses.append(i)
            if MD_STATUS_BAD.search(line.rstrip('\r\n')):illegal.append(i)
    counts={term:len(re.findall(r'(?<![A-Za-z0-9_])'+re.escape(term)+r'(?![A-Za-z0-9_])',text)) for term in ('DONE','DONE_C')}
    counts[HUMAN]=text.count(HUMAN)
    return {'file':str(path),'tokens':counts,'legacy_runtime_line_candidates':statuses,
            'semantic_conversion_candidates':changes,'suspected_status_collision_lines':illegal,
            'would_change':bool(changes)}


def run(mode:str,src:Path,model:Path,output:Path|None=None)->dict[str,Any]:
    ontology=load_model(model)
    problems=validate_model(ontology)
    if problems:raise ValueError('model invalid: '+ '; '.join(problems))
    if mode=='check-model':return {'status':'PASS','concepts':len(ontology['concepts']),
                                    'stage':ontology['stage'],'machine_id':MACHINE,'display_label':HUMAN,
                                    'legacy_runtime_status_preserved':LEGACY}
    fs=files_in(src)
    if not fs:raise ValueError('no supported files found')
    if mode=='convert':
        if output is None:raise ValueError('--output is required for convert')
        if output.exists():raise ValueError('output already exists, choose a new staging location')
        root=src.resolve() if src.is_dir() else src.resolve().parent
        outabs=output.resolve()
        if outabs==root or root in outabs.parents:
            raise ValueError('output must be outside the source KB tree')
    results=[];converted=[];prepared=[]
    for path in fs:
        text=path.read_bytes().decode('utf-8-sig')
        record=audit_one(path,text)
        new,changes=change_one(path,text)
        results.append(record)
        prepared.append((path,new,changes))
    if mode=='convert' and any(r['suspected_status_collision_lines'] for r in results):
        raise ValueError('DONE_C found in runtime status fields; inspect plan and correct the meaning before staging')
    if mode=='convert':
        for path,new,changes in prepared:
            if not changes:continue
            base=src if src.is_dir() else src.parent
            relative=path.relative_to(base)
            target=output/relative
            target.parent.mkdir(parents=True,exist_ok=True)
            # Preserve original BOM, CRLF, quoting and all unchanged CSV cells.
            target.write_bytes((b'\xef\xbb\xbf' if path.read_bytes().startswith(b'\xef\xbb\xbf') else b'')+new.encode('utf-8'))
            if target.read_bytes().decode('utf-8-sig')!=new:raise IOError('staging read-back mismatch: '+str(target))
            converted.append(str(target))
    return {'status':'PASS','mode':mode,'model':str(model),'source':str(src),'files_scanned':len(results),
            'files_with_changes':sum(int(x['would_change']) for x in results),
            'candidate_replacements':sum(len(x['semantic_conversion_candidates']) for x in results),
            'suspected_status_collisions':sum(len(x['suspected_status_collision_lines']) for x in results),
            'staged_files':converted,'source_files_modified':False,'results':results}


def self_test()->dict[str,Any]:
    data={'stage':'EXPERIMENT_NOT_ORG_STANDARD','concepts':[{'id':'adnc:completion','machine_id':'DONE_C',
          'display_label':'完了_C','legacy_runtime_tokens':['DONE']}],'relations':[]}
    with tempfile.TemporaryDirectory(prefix='adnc_ontology_lite_') as td:
        base=Path(td); model=base/'ontology_lite.json'; model.write_text(json.dumps(data,ensure_ascii=False))
        kb=base/'org-kb';kb.mkdir()
        (kb/'manual.md').write_text('概念ID: DONE\nstatus: DONE\n通常の完了です。\n',encoding='utf-8')
        (kb/'state.json').write_text('{"concept_id": "DONE", "status": "DONE"}\n',encoding='utf-8')
        (kb/'mapping.csv').write_text('concept_id,status,notes\nDONE,DONE,完了\n',encoding='utf-8')
        (kb/'other.txt').write_text('DONE は状態として維持。\n',encoding='utf-8')
        (kb/'collision.md').write_text('status: DONE_C\n',encoding='utf-8')
        (kb/'fenced.md').write_text('```yaml\n概念ID: DONE\n```\n',encoding='utf-8')
        (kb/'crlf.md').write_bytes('概念ID: DONE\r\nstatus: DONE\r\n'.encode('utf-8'))
        assert not validate_model(data)
        plan=run('plan',kb,model)
        assert plan['files_scanned']==7
        assert plan['candidate_replacements']==4
        assert plan['suspected_status_collisions']==1
        out=base/'stage'
        try:run('convert',kb,model,out)
        except ValueError as exc: assert 'status fields' in str(exc)
        else:raise AssertionError('status collision should block staging')
        assert not out.exists()
        (kb/'collision.md').unlink()
        result=run('convert',kb,model,out)
        assert result['source_files_modified'] is False
        assert len(result['staged_files'])==4
        assert (kb/'manual.md').read_text(encoding='utf-8').startswith('概念ID: DONE')
        assert (out/'manual.md').read_text(encoding='utf-8').startswith('概念ID: DONE_C\nstatus: DONE\n')
        assert json.loads((out/'state.json').read_text())=={'concept_id':'DONE_C','status':'DONE'}
        with (out/'mapping.csv').open(newline='',encoding='utf-8') as fh:
            assert list(csv.DictReader(fh))[0]=={'concept_id':'DONE_C','status':'DONE','notes':'完了'}
        assert not (out/'other.txt').exists()
        assert not (out/'collision.md').exists()
        assert not (out/'fenced.md').exists()
        assert (out/'crlf.md').read_bytes()==b'\xe6\xa6\x82\xe5\xbf\xb5ID: DONE_C\r\nstatus: DONE\r\n'
        try:run('convert',kb,model,out)
        except ValueError:pass
        else:raise AssertionError('existing output must fail closed')
        # Regression: quoted CSV and blank lines keep every unrelated source byte.
        csv_source='concept_id,status,notes\r\n"DONE","DONE","memo"\r\n\r\n'
        csv_result,csv_changes=convert_csv(csv_source)
        assert csv_result=='concept_id,status,notes\r\n"DONE_C","DONE","memo"\r\n\r\n'
        assert len(csv_changes)==1
        # Regression: JSON key/value may be separated by line breaks.
        json_record=audit_one(base/'status.json','{\n"concept_id":"DONE",\n"status":\n"DONE_C"\n}')
        assert json_record['suspected_status_collision_lines']==[3]
        # Regression: comment-suffixed invalid status must block conversion.
        comment_record=audit_one(base/'comment.md','概念ID: DONE\nstatus: DONE_C # mistaken\n')
        assert comment_record['suspected_status_collision_lines']==[2]
        # Regression: fenced code samples are not real runtime values.
        sample_record=audit_one(base/'example.md','概念ID: DONE\n```yaml\nstatus: DONE_C\n```\n')
        assert not sample_record['suspected_status_collision_lines']
        bad=dict(data);bad['concepts']=[dict(data['concepts'][0],machine_id='DONE')]
        assert validate_model(bad)
        assert run('check-model',kb,model)['status']=='PASS'
    return {'status':'PASS','cases':['model_validation','manual_concept_field_conversion','json_preserved_structure',
      'csv_semantic_only','legacy_runtime_status_preserved','unrelated_document_unchanged',
      'status_collision_reported','staging_readback','source_unchanged','existing_output_refused',
      'bad_model_refused','fenced_code_protected','crlf_preserved','collision_blocks_staging',
      'csv_quotes_preserved','csv_blank_lines_preserved','json_multiline_status_collision',
      'markdown_status_comment_collision','markdown_fenced_status_ignored']}


def main(argv:list[str]|None=None)->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',nargs='?',choices=['check-model','audit','plan','convert'])
    p.add_argument('path',nargs='?',type=Path)
    p.add_argument('--model',type=Path,default=Path(__file__).with_name('ontology_lite.json'))
    p.add_argument('--output',type=Path,help='new staging folder outside original KB')
    p.add_argument('--self-test',action='store_true')
    a=p.parse_args(argv)
    try:
        if a.self_test: result=self_test()
        elif a.mode=='check-model':result=run('check-model',a.path or Path('.'),a.model,a.output)
        elif a.mode and a.path:result=run(a.mode,a.path,a.model,a.output)
        else:p.error('specify MODE and PATH, or --self-test')
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except (OSError,ValueError,UnicodeError,csv.Error) as e:
        print(json.dumps({'status':'FAIL','error':str(e)},ensure_ascii=False),file=sys.stderr)
        return 2

if __name__=='__main__':raise SystemExit(main())