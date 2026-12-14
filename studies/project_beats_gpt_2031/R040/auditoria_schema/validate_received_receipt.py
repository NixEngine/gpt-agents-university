"""Read-only, finite JSON Schema validation of two received declared contracts.

No document aliases are rewritten. No received code, server or hardware is run.
Full originals remain in the receiving agent's private acquisition directory.
"""
from pathlib import Path
import argparse, datetime, hashlib, importlib.metadata, json, platform, re
from jsonschema import Draft202012Validator, FormatChecker

def sha(data):
    return hashlib.sha256(data).hexdigest()

def strict_object(pairs):
    obj={}
    for k,v in pairs:
        if k in obj:
            raise ValueError('duplicate JSON key: '+k)
        obj[k]=v
    return obj

def strict_json(data):
    def reject_constant(value):
        raise ValueError('non-finite JSON token: '+value)
    return json.loads(data.decode('utf-8'), object_pairs_hook=strict_object, parse_constant=reject_constant)

def pointer(parts):
    return ''.join('/'+str(p).replace('~','~0').replace('/','~1') for p in parts)

def validate(instance, schema, base_pointer, schema_name, schema_bytes):
    Draft202012Validator.check_schema(schema)
    validator=Draft202012Validator(schema, format_checker=FormatChecker())
    errors=[]
    for e in validator.iter_errors(instance):
        row={'instance_pointer':base_pointer+pointer(e.absolute_path),
             'schema_pointer':pointer(e.absolute_schema_path),
             'keyword':e.validator,'message':e.message}
        if e.validator=='required':
            match=re.fullmatch(r"'(.+)' is a required property",e.message)
            if match:
                row['missing_property']=match.group(1)
                row['missing_pointer']=row['instance_pointer']+pointer([match.group(1)])
        errors.append(row)
    errors.sort(key=lambda e:(e['instance_pointer'],e['schema_pointer'],e['message']))
    required=schema.get('required',[])
    properties=schema.get('properties',{})
    return {'schema_name':schema_name,'schema_sha256':sha(schema_bytes),
            'instance_pointer':base_pointer,'declared_schema':instance.get('schema'),
            'conforms':not errors,'error_count':len(errors),'errors':errors,
            'required_properties_present':[x for x in required if x in instance],
            'required_properties_missing':[x for x in required if x not in instance],
            'declared_properties_present':[x for x in properties if x in instance],
            'additional_properties':sorted(set(instance)-set(properties)),
            'no_alias_rewriting':True}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--receipt',type=Path,required=True)
    ap.add_argument('--schemas',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    if args.output.exists():
        raise SystemExit('output already exists; preserve prior run')
    raw=args.receipt.read_bytes()
    original_sha=sha(raw)
    document=strict_json(raw)
    contract_names=['x9_deployment_receipt.schema.json','embedding_profile.schema.json']
    instances=[document,document['stage2_and_stage3_rag_ram_ecc']['embedding_profile']]
    pointers=['','/stage2_and_stage3_rag_ram_ecc/embedding_profile']
    rows=[]
    for name,instance,base in zip(contract_names,instances,pointers):
        schema_bytes=(args.schemas/name).read_bytes()
        rows.append(validate(instance,strict_json(schema_bytes),base,name,schema_bytes))
    if sha(args.receipt.read_bytes())!=original_sha:
        raise RuntimeError('input changed during validation')
    result={'schema':'GPT2031.R040.received-schema-check.v1',
      'created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'source':{'title':'R038_x9_deployment_receipt_v1.json','author':'Gemini Antigravity X9',
                'bytes':len(raw),'sha256':original_sha},
      'runtime':{'python':platform.python_version(),'jsonschema':importlib.metadata.version('jsonschema'),
                 'referencing':importlib.metadata.version('referencing'),'validator':'Draft202012Validator',
                 'format_checker':'FormatChecker','strict_json_no_duplicates_or_nonfinite':True},
      'validator_source_sha256':sha(Path(__file__).read_bytes()),
      'originals_unchanged':True,'validators':rows,
      'result_scope':'Structural conformance of the exact received bytes to the declared R038 contracts. Does not decide factual truth, hardware execution, numeric correctness, code compliance or physical validity.',
      'new_hardware_executions':0,'received_code_executed':False,'aliases_rewritten':False}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'source_sha256':original_sha,'checks':[{'schema':r['schema_name'],'conforms':r['conforms'],'error_count':r['error_count'],'missing_required':r['required_properties_missing'],'additional':r['additional_properties']} for r in rows],'originals_unchanged':True},ensure_ascii=False))

if __name__=='__main__':
    main()
