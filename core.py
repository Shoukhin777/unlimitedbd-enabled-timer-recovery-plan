from __future__ import annotations
import json, hashlib, re

def obj(value, required, optional=()):
    if not isinstance(value,dict) or not required.issubset(value) or set(value)-set(required)-set(optional):
        raise ValueError("invalid object fields")

def label(value):
    if not isinstance(value,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}",value):
        raise ValueError("invalid identifier")
    return value

def labels(value):
    if not isinstance(value,list) or len(value)>10000: raise ValueError("invalid identifiers")
    result=[label(x) for x in value]
    if len(set(result))!=len(result): raise ValueError("duplicate identifier")
    return sorted(result)

def integer(value, lo, hi):
    if type(value) is not int or not lo<=value<=hi: raise ValueError("integer out of range")
    return value

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()).hexdigest()
def evaluate(d):
    obj(d,{'allowlist','observations','ownership_verified'})
    allow=labels(d['allowlist']); obs=d['observations']
    if type(d['ownership_verified']) is not bool or not isinstance(obs,dict): raise ValueError("invalid observations")
    actions={}
    for name in allow:
        if not name.endswith('.timer'): raise ValueError("only timer names permitted")
        o=obs.get(name)
        if o is None: actions[name]='inspect_missing'; continue
        obj(o,{'enabled','active'})
        if any(type(o[k]) not in (bool,type(None)) for k in ('enabled','active')): raise ValueError("invalid state")
        if o['enabled'] is None or o['active'] is None: action='inspect_unknown'
        elif not o['enabled']: action='preserve_disabled'
        elif o['active']: action='no_action'
        elif not d['ownership_verified']: action='hold_ownership'
        else: action='request_existing_timer_start'
        actions[name]=action
    return {'actions':actions,'start_candidates':[k for k,v in actions.items() if v=='request_existing_timer_start'],'changes_applied':False}
