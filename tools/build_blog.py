"""Builds blog/ from tools/posts/*.html, and updates the blog entries in sitemap.xml.
Run from the repo root: python3 tools/build_blog.py"""
import glob,os,re,json,datetime
from html import escape as E
R='https://globriddge.co'
ARR='<i><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg></i>'
pic=lambda i,w:f'https://images.pexels.com/photos/{i}/pexels-photo-{i}.jpeg?auto=compress&cs=tinysrgb&w={w}'
nice=lambda d:datetime.date.fromisoformat(d).strftime('%d %B %Y').lstrip('0')
T=open('insights.html').read()
ab=lambda h:re.sub(r'(href|src)="(?!https?:|/|#|mailto:|tel:|data:)([^"]+)"',r'\1="/\2"',h)
HEAD,BODY=T[:T.index('<title>')],T[T.index('<body'):T.index('<main')]
BODY=ab(BODY).replace(' aria-current="page"','').replace('<a href="/blog/">Blog</a>','<a href="/blog/" aria-current="page">Blog</a>')
FOOT=ab(T[T.index('</main>'):]); HELP=ab(T[T.index('<section class="sec"><div class="wrap"><div class="help">'):T.index('</main>')])
STATIC=ab(''.join(re.findall(r'<(?:link rel="(?:icon|apple-touch-icon|preload|preconnect|stylesheet|manifest)"|script>try|meta name="(?:theme-color|author|format-detection|geo[^"]*)")[^\n]*\n',T)))
ORG={"@type":"Organization","@id":R+"/#organization","name":"Globriddge","url":R+"/","logo":{"@type":"ImageObject","url":R+"/brand-logo.png"}}
def head(t,d,u,img,typ,extra,ld):
    o=lambda p,v:f'<meta property="{p}" content="{E(v)}">\n'
    return (HEAD+f'<title>{E(t)}</title>\n<meta name="description" content="{E(d)}">\n<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">\n<link rel="canonical" href="{u}">\n<link rel="alternate" type="application/rss+xml" title="Globriddge blog" href="/blog/feed.xml">\n'
     +o('og:type',typ)+o('og:site_name','Globriddge')+o('og:locale','en_IN')+o('og:title',t)+o('og:description',d)+o('og:url',u)+o('og:image',img)+extra
     +f'<meta name="twitter:card" content="summary_large_image">\n'+STATIC+f'<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@graph":ld},ensure_ascii=False)}</script>\n</head>\n')
def crumbs(*x): return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate(x)]}
posts=[]
for f in glob.glob('tools/posts/*.html'):
    h,b=open(f).read().split('\n---\n',1); b,s=b.split('\n===\n')
    p=dict(l.split(': ',1) for l in h.strip().split('\n')); p.update(slug=os.path.basename(f)[:-5],body=b.strip(),src=[l.split('|') for l in s.strip().split('\n')])
    p['url']=f"{R}/blog/{p['slug']}.html"; p['min']=max(2,round(len(re.sub('<[^>]+>',' ',b).split())/200)); p.setdefault('updated',p['date'])
    assert len(p['desc'])<=165,(p['slug'],len(p['desc'])); posts.append(p)
posts.sort(key=lambda p:p['slug']); posts.sort(key=lambda p:(p['date'],p.get('time','00:00')),reverse=True)
def card(p): return f'<a class="icard ins" href="/blog/{p["slug"]}.html"><div class="ph"><img width="1000" height="666" src="{E(pic(p["img"],1000))}" alt="{E(p["alt"])}" loading="lazy" decoding="async"></div><div class="ib"><span class="tagx">{E(p["tag"])}</span><h3>{E(p["title"])}</h3><p>{E(p["desc"])}</p><p class="pdate">{nice(p["date"])} · {p["min"]} min read</p><span class="more">Read {ARR}</span></div></a>'
os.makedirs('blog',exist_ok=True)
for p in posts:
    ld=[ORG,{"@type":"BlogPosting","@id":p['url']+"#post","headline":p['title'],"description":p['desc'],"image":pic(p['img'],1600),"url":p['url'],"mainEntityOfPage":p['url'],"datePublished":p['date'],"dateModified":p['updated'],"inLanguage":"en-IN","articleSection":p['tag'].title(),"author":{"@id":ORG["@id"]},"publisher":{"@id":ORG["@id"]}},crumbs(("Home",R+"/"),("Blog",R+"/blog/"),(p['title'],p['url']))]
    su,sn=p['service'].split('|'); more=[q for q in posts if q is not p][:4]
    h=head(p['seo'],p['desc'],p['url'],pic(p['img'],1200),'article',f'<meta property="article:published_time" content="{p["date"]}">\n<meta property="article:modified_time" content="{p["updated"]}">\n',ld)+BODY
    h+=f'<main id="main" class="post"><section class="phero has-img"><div class="wrap"><nav class="crumb" aria-label="Breadcrumb"><a href="/index.html">Home</a><span>/</span><a href="/blog/">Blog</a><span>/</span><span>{E(p["tag"].capitalize())}</span></nav><h1>{E(p["title"])}</h1><p class="lede">{E(p["desc"])}</p><p class="pdate">By Globriddge · <time datetime="{p["date"]}">{nice(p["date"])}</time> · {p["min"]} min read</p><figure class="pfig"><img width="2000" height="1333" fetchpriority="high" src="{E(pic(p["img"],2000))}" alt="{E(p["alt"])}" decoding="async"></figure></div></section>'
    h+=f'<section class="sec" style="padding-top:40px"><div class="wrap"><article class="prose">{p["body"]}<section><h2>Need a hand?</h2><p>This is the kind of work our <a href="/{su}">{E(sn)}</a> team does. <a href="/contact.html">Tell us what you use today</a> and we will tell you what we would change first.</p></section><section class="srcs"><h2>Sources</h2><ul>'+''.join(f'<li><a href="{E(u)}" rel="noopener" target="_blank">{E(n)}</a></li>' for n,u in p['src'])+'</ul></section></article></div></section>'
    if more: h+=f'<section class="sec soft"><div class="wrap"><h2 class="h2">Read next</h2><div class="igrid g4">{"".join(map(card,more))}</div></div></section>'
    open(f'blog/{p["slug"]}.html','w').write(h+HELP+FOOT)
d='Plain-language articles on AI, automation, GST software, WhatsApp and data protection for Indian businesses, from the Globriddge team in Pune.'
t='Blog: AI, Automation and Compliance for Indian Business | Globriddge'
ld=[ORG,{"@type":"Blog","@id":R+"/blog/#blog","name":"Globriddge blog","url":R+"/blog/","description":d,"inLanguage":"en-IN","publisher":{"@id":ORG["@id"]},"blogPost":[{"@type":"BlogPosting","headline":p['title'],"url":p['url'],"datePublished":p['date']} for p in posts[:20]]},crumbs(("Home",R+"/"),("Blog",R+"/blog/"))]
N=24; pages=[posts[k:k+N] for k in range(0,len(posts),N)] or [[]]
name=lambda n:'' if n==1 else f'page-{n}.html'
for f in glob.glob('blog/page-*.html'): os.remove(f)
for n,ps in enumerate(pages,1):
    u=R+'/blog/'+name(n); tt=t if n==1 else f'Blog, page {n} | Globriddge'
    nav='' if len(pages)==1 else '<nav class="pager" aria-label="Blog pages">'+(f'<a href="/blog/{name(n-1)}">Newer posts</a>' if n>1 else '')+f'<span>Page {n} of {len(pages)}</span>'+(f'<a href="/blog/{name(n+1)}">Older posts</a>' if n<len(pages) else '')+'</nav>'
    open('blog/'+(name(n) or 'index.html'),'w').write(head(tt,d if n==1 else f'{d} Page {n}.',u,R+'/og-image.png','website','',ld)+BODY+f'<main id="main"><section class="phero" style="padding-bottom:0"><div class="wrap"><nav class="crumb" aria-label="Breadcrumb"><a href="/index.html">Home</a><span>/</span><span>Blog</span></nav><h1 data-words>What changed, and <span class="hl">what to do.</span></h1><p class="lede">{d}</p></div></section><section class="sec" style="padding-top:20px"><div class="wrap"><div class="igrid g4">{"".join(map(card,ps))}</div>{nav}</div></section>'+HELP+FOOT)
rfc=lambda x:datetime.date.fromisoformat(x).strftime('%a, %d %b %Y 09:00:00 +0530')
open('blog/feed.xml','w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Globriddge blog</title><link>{R}/blog/</link><description>{E(d)}</description><language>en-in</language>'+''.join(f'<item><title>{E(p["title"])}</title><link>{p["url"]}</link><guid>{p["url"]}</guid><pubDate>{rfc(p["date"])}</pubDate><description>{E(p["desc"])}</description></item>' for p in posts[:30])+'</channel></rss>\n')
s=re.sub(r'  <url><loc>'+re.escape(R)+r'/blog/.*?</url>\n','',open('sitemap.xml').read(),flags=re.S)
s=s.replace('</urlset>',f'  <url><loc>{R}/blog/</loc><lastmod>{max(p["updated"] for p in posts)}</lastmod></url>\n'+''.join(f'  <url><loc>{p["url"]}</loc><lastmod>{p["updated"]}</lastmod></url>\n' for p in posts)+'</urlset>')
open('sitemap.xml','w').write(s); print(len(posts),'posts built')
