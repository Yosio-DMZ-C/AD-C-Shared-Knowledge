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
    if not isinstance(concepts,list):
        return ['concepts must be a list']
    ids=[]
    for entry in concepts:
        ident=entry.get('id') if isinstance(entry,dict) else None
        if not isinstance(ident,str) or not ident.strip():
            problems.append('invalid concept id')
        else:
            ids.append(ident)
    if len(set(ids))!=len(concepts): problems.append('duplicate or invalid concept ids')
    if ids.count('adnc:completion')!=1:
        problems.append('exactly one adnc:completion concept is required')
    for c in concepts:
        if not isinstance(c,dict):
            problems.append('invalid concept object');continue
        if c.get('id')=='adnc:completion':
            if (c.get('machine_id'),c.get('display_label'))!=(MACHINE,HUMAN):
                problems.append('adnc:completion must use DONE_C/完了_C as concept labels')
            if LEGACY not in c.get('legacy_runtime_tokens',[]):
                problems.append('legacy DONE runtime status must be preserved')
            if c.get('runtime_status_alias') is not False:
                problems.append('runtime_status_alias must be explicitly false')
            if c.get('machine_id') in c.get('legacy_runtime_tokens',[]):
                problems.append('semantic id cannot be a runtime status alias')
            if LEGACY in c.get('aliases',[]):
                problems.append('DONE runtime status cannot be an ontology alias')
    relations=data.get('relations',[])
    if not isinstance(relations,list):
        problems.append('relations must be a list')
        relations=[]
    for rel in relations:
        if not isinstance(rel,dict):
            problems.append('invalid relation object');continue
        if rel.get('subject') not in ids: problems.append('orphan relation source')
        obj=rel.get('object','')
        if not isinstance(obj,str):
            problems.append('invalid relation target')
        elif obj.startswith('adnc:') and obj not in ids:
            problems.append('orphan relation target')
    if not isinstance(data.get('stage'),str) or not data.get('stage','').startswith('EXPERIMENT'):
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
        # Four spaces or a tab starts indented Markdown code, not a live ID field.
        if re.match(r'^(?: {4,}|\t)',line):
            parts.append((line,True));continue
        m=re.match(r'^ {0,3}(`{3,}|~{3,})([^\r\n]*)',line)
        if m:
            token,tail=m.groups()
            if not fenced:
                fenced=True;fence_char=token[0];fence_len=len(token)
            elif token[0]==fence_char and len(token)>=fence_len and not tail.strip():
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
    # Lists exported by organisations may start with blank CSV records.
    header_index=next((i for i,row in enumerate(rows) if row),None)
    if header_index is None:return text,[]
    header=[v for v,_,_ in rows[header_index]]
    target_indices=[i for i,name in enumerate(header) if name.strip() in CONCEPT_FIELDS]
    if not target_indices:return text,[]
    changes=[];replacements=[]
    for rownum,row in enumerate(rows[header_index+1:],start=header_index+2):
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


def parsed_json(text:str)->Any:
    """Decode JSON semantics (including Unicode escapes); reject duplicate keys."""
    def unique_pairs(pairs):
        obj={}
        for key,value in pairs:
            if key in obj:
                raise ValueError('duplicate JSON key; manual review required: '+key)
            obj[key]=value
        return obj
    return json.loads(text,object_pairs_hook=unique_pairs)


def json_status_values(value:Any)->list[str]:
    """Walk nested arrays/objects, inspecting the actual parsed status meaning."""
    found=[]
    if isinstance(value,dict):
        for key,child in value.items():
            if key.casefold() in STATUS_FIELDS and isinstance(child,str):
                found.append(child)
            found.extend(json_status_values(child))
    elif isinstance(value,list):
        for child in value:found.extend(json_status_values(child))
    return found


def change_one(path:Path,text:str)->tuple[str,list[dict[str,str]]]:
    changes=[]
    suffix=path.suffix.lower()
    if suffix=='.csv':return convert_csv(text)
    if suffix=='.json':
        # Refuse invalid data instead of corrupting JSON or silently reformatting it.
        parsed_json(text)
        def edit_json(m:re.Match[str])->str:
            changes.append({'line':str(text.count('\n',0,m.start())+1), 'field':'explicit concept id', 'from':LEGACY,'to':MACHINE})
            return m.group(1)+MACHINE+m.group(2)
        updated=JSON_ASSIGN.sub(edit_json,text)
        if changes:parsed_json(updated)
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
        rows=csv_cells_with_spans(text)
        header_index=next((i for i,row in enumerate(rows) if row),None)
        if header_index is not None:
            keys=[v for v,_,_ in rows[header_index]]
            status_idxs=[idx for idx,key in enumerate(keys) if key.strip().casefold() in STATUS_FIELDS]
            for row in rows[header_index+1:]:
                for idx in status_idxs:
                    if idx>=len(row):continue
                    val,start,_=row[idx]
                    line=text.count('\n',0,start)+1
                    if val.strip()==LEGACY:statuses.append(line)
                    if val.strip()==MACHINE:illegal.append(line)
    elif suffix=='.json':
        # JSON escapes are semantically decoded before assessing runtime status.
        values=json_status_values(parsed_json(text))
        raw_normal=[text.count('\n',0,m.start())+1 for m in re.finditer(
            r'"(?:status|status_code|job_status|state|状態|ステータス|queue_status)"\s*:\s*"DONE"',text,re.I)]
        raw_bad=[text.count('\n',0,m.start())+1 for m in JSON_STATUS_BAD.finditer(text)]
        normal_count=sum(1 for val in values if val.strip()==LEGACY)
        bad_count=sum(1 for val in values if val.strip()==MACHINE)
        statuses=raw_normal[:normal_count]+[1]*max(0,normal_count-len(raw_normal))
        illegal=raw_bad[:bad_count]+[1]*max(0,bad_count-len(raw_bad))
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
          'display_label':'完了_C','legacy_runtime_tokens':['DONE'],
          'runtime_status_alias':False,'aliases':['完了']}],'relations':[]}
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
        # Reviewer regressions: encoded and nested status values block staging.
        for input_json in ('{"st\\u0061tus":"DONE_C","concept_id":"DONE"}',
                           '{"status":"D\\u004fNE_C","concept_id":"DONE"}',
                           '{"items":[{"status":"DONE_C","concept_id":"DONE"}]}'):
            p=kb/'review.json';p.write_text(input_json,encoding='utf-8')
            recorded=audit_one(p,input_json)
            assert recorded['suspected_status_collision_lines'], input_json
            blocked=base/('blocked'+str(len(input_json)))
            try:run('convert',kb,model,blocked)
            except ValueError:pass
            else:raise AssertionError('escaped/nested status collision must block')
            assert not blocked.exists()
            p.unlink()
        # Genuine nested explicit concept ID is changed, status is not.
        p=kb/'review.json'
        p.write_text('{"nested":{"concept_id":"DONE","status":"DONE"}}',encoding='utf-8')
        out2=base/'stage_review'
        result2=run('convert',kb,model,out2)
        assert result2['candidate_replacements']>=1
        assert json.loads((out2/'review.json').read_text())=={'nested':{'concept_id':'DONE_C','status':'DONE'}}
        p.unlink()
        # Markdown: 4-space code and false closing fence must remain verbatim.
        md='    概念ID: DONE\n```yaml\n概念ID: DONE\n```trailing\n概念ID: DONE\n```\n概念ID: DONE\n'
        converted,ch=change_one(base/'review.md',md)
        assert converted.count('概念ID: DONE_C')==1 and len(ch)==1
        assert '    概念ID: DONE' in converted and '```trailing\n概念ID: DONE' in converted
        # CSV leading blank rows, whitespace-padded invalid status, and formatting.
        inp='\r\nconcept_id,status,notes\r\n"DONE"," DONE_C ","unchanged"\r\n'
        record=audit_one(base/'review.csv',inp)
        assert record['suspected_status_collision_lines']
        converted,ch=change_one(base/'review.csv',inp)
        assert converted=='\r\nconcept_id,status,notes\r\n"DONE_C"," DONE_C ","unchanged"\r\n'
        assert len(ch)==1
        # Schema invariants: missing completion, true runtime alias, DONE alias.
        without={**data,'concepts':[]}
        assert validate_model(without)
        alias_on={**data,'concepts':[dict(data['concepts'][0],runtime_status_alias=True)]}
        assert validate_model(alias_on)
        runtime_alias={**data,'concepts':[dict(data['concepts'][0],aliases=['DONE'])]}
        assert validate_model(runtime_alias)
        assert validate_model({**data,'concepts':[{'id':[]}]})
        assert validate_model({**data,'relations':[{'subject':'adnc:completion','object':None}]})
        assert run('check-model',kb,model)['status']=='PASS'
    return {'status':'PASS','cases':['model_validation','manual_concept_field_conversion','json_preserved_structure',
      'csv_semantic_only','legacy_runtime_status_preserved','unrelated_document_unchanged',
      'status_collision_reported','staging_readback','source_unchanged','existing_output_refused',
      'bad_model_refused','fenced_code_protected','crlf_preserved','collision_blocks_staging',
      'csv_quotes_preserved','csv_blank_lines_preserved','json_multiline_status_collision',
      'markdown_status_comment_collision','markdown_fenced_status_ignored',
       'json_escaped_status_key','json_escaped_status_value','json_nested_collision',
       'json_nested_concept_id','markdown_indented_code','markdown_false_closing_fence',
       'csv_leading_blank_records','csv_padded_status_collision',
       'model_missing_completion','model_runtime_alias_true','model_legacy_done_alias_rejected',
       'invalid_concept_type_rejected','invalid_relation_target_rejected']}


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