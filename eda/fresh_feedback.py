"""Fresh Feedback v1: only Karel owns and edits feedback records."""
import os
import uuid
import json
import urllib.request
import urllib.parse
import urllib.error
import hmac
import secrets

class Unavailable(Exception):
    pass

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def call(app_code, method, data=None, params=None):
    root=os.getenv('KAREL_FEEDBACK_URL','').strip().rstrip('/')
    key=os.getenv('KAREL_FEEDBACK_KEY','').strip()
    u=urllib.parse.urlsplit(root)
    if u.scheme!='https' or not u.hostname or u.username or u.password or u.query or u.fragment or u.path or len(key)<32:
        raise Unavailable('not_configured')
    url=root+'/v1/feedback/'+app_code
    if params: url+='?'+urllib.parse.urlencode(params)
    req=urllib.request.Request(url,method=method,data=json.dumps(data).encode('utf-8') if data is not None else None,
        headers={'Authorization':'Bearer '+key,'Accept':'application/json','Content-Type':'application/json'})
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=10) as response:
            raw=response.read(2_000_001)
        if len(raw)>2_000_000: raise ValueError()
        result=json.loads(raw)
        if not isinstance(result,dict): raise ValueError()
        return result
    except (OSError,ValueError):
        raise Unavailable('unconfirmed') from None

def submit(app_code, actor, data):
    if not isinstance(data,dict): raise ValueError()
    identifier=data.get('source_id')
    try:
        if not isinstance(identifier,str) or str(uuid.UUID(identifier))!=identifier: raise ValueError()
    except (TypeError,ValueError,AttributeError): raise ValueError() from None
    category=data.get('category'); message=data.get('message')
    if category not in ('bug','idea','other') or not isinstance(message,str) or not 5<=len(message.strip())<=3000: raise ValueError()
    payload=dict(source_id=identifier,user_id=str(actor['id']),display_name=str(actor.get('name') or '')[:190],category=category,message=message.strip())
    result=call(app_code,'POST',data=payload)
    row=result.get('record')
    if result.get('ok') is not True or not isinstance(row,dict) or row.get('app_code')!=app_code or any(row.get(k)!=v for k,v in payload.items() if k!='display_name'):
        raise Unavailable('unconfirmed')
    return row

def list_page(app_code, actor, after_id):
    params=dict(after_id=max(0,after_id),limit=100)
    if not actor.get('admin'): params['user_id']=str(actor['id'])
    result=call(app_code,'GET',params=params)
    rows=result.get('records')
    if not isinstance(rows,list) or not isinstance(result.get('has_more'),bool) or not isinstance(result.get('next_after_id'),int):
        raise Unavailable('invalid_response')
    if any(not isinstance(r,dict) or r.get('app_code')!=app_code or (not actor.get('admin') and r.get('user_id')!=str(actor['id'])) for r in rows):
        raise Unavailable('invalid_scope')
    return result

def register_flask(app, app_code, identity, path='/feedback', name='fresh_feedback', csrf_kind='own', back='/', guard=None):
    from flask import Blueprint, request, session, abort, jsonify, render_template, make_response
    bp=Blueprint(name,__name__)
    def token():
        if csrf_kind=='ema': return session.get('csrf','')
        if csrf_kind=='wtf':
            from flask_wtf.csrf import generate_csrf
            return generate_csrf()
        return session.setdefault('fresh_feedback_csrf',secrets.token_urlsafe(32))
    def protect(view):
        return guard(view) if guard else view
    @bp.get(path)
    @protect
    def page():
        actor=identity()
        if not actor: abort(401)
        try:
            result=list_page(app_code,actor,request.args.get('after_id',0,type=int))
            unavailable=False
        except Unavailable:
            result=dict(records=[],has_more=False,next_after_id=0); unavailable=True
        response=make_response(render_template('fresh_feedback.html',rows=result['records'],has_more=result['has_more'],
            next_after_id=result['next_after_id'],unavailable=unavailable,feedback_path=path,feedback_back=back,feedback_csrf=token(),feedback_admin=actor.get('admin',False)),503 if unavailable else 200)
        response.headers['Cache-Control']='no-store'
        return response
    @bp.post(path+'/submit')
    @protect
    def send():
        actor=identity()
        if not actor: abort(401)
        provided=request.headers.get('X-CSRF-Token','')
        if csrf_kind=='wtf':
            from flask_wtf.csrf import validate_csrf
            from wtforms.validators import ValidationError
            try: validate_csrf(provided)
            except ValidationError: abort(403)
        else:
            expected=token()
            if not provided or not expected or not hmac.compare_digest(str(expected).encode(),provided.encode()): abort(403)
        try:
            submit(app_code,actor,request.get_json(silent=True))
            return jsonify(ok=True)
        except ValueError:
            return jsonify(ok=False,error='Neplatný podnět.'),400
        except Unavailable:
            return jsonify(ok=False,error='Uložení v Karlovi nebylo potvrzeno.'),503
    app.register_blueprint(bp)
