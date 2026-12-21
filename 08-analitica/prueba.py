import os, json, urllib.parse as u, urllib.request as r, urllib.error
V="https://graph.facebook.com/v27.0/"; ig=os.environ["IG_USER_ID"]; pg=os.environ["FB_PAGE_ID"]
def g(ruta,tok,**k):
    k["access_token"]=tok
    try: return json.loads(r.urlopen(V+ruta+"?"+u.urlencode(k),timeout=60).read())
    except urllib.error.HTTPError as e: return {"ERR":e.read().decode()[:300].replace(tok,"***")}
bd="business_discovery.username(jonhernandezia){username,name,biography,followers_count,media_count,media.limit(3){timestamp,media_type,media_product_type,like_count,comments_count,view_count,permalink}}"
toks={"IG":os.environ["IG_TOKEN"],"FB":os.environ["FB_PAGE_TOKEN"]}
p=g(pg,toks["FB"],fields="access_token").get("access_token")
if p: toks["PAGINA"]=p
for n,t in toks.items():
    d=g("debug_token",t,input_token=t).get("data",{})
    print(n,{k:d.get(k) for k in("type","application","is_valid","expires_at","scopes")})
    print(n,"discovery",json.dumps(g(ig,t,fields=bd),ensure_ascii=False)[:900])
    print(n,"pagina",json.dumps(g(pg,t,fields="name,followers_count,fan_count"),ensure_ascii=False)[:300])
    print(n,"videos",json.dumps(g(pg+"/video_reels",t,fields="id,description,created_time,views,likes.summary(true).limit(0),comments.summary(true).limit(0)",limit=3),ensure_ascii=False)[:600])
