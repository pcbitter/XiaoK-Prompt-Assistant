import html,json,secrets,webbrowser,sys
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
from engine import options,predict,root,Image
Image.MAX_IMAGE_PIXELS=40000000
path='/'+secrets.token_urlsafe(24)
prefs=root/"picker-settings.json"
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def reply(self,data,mime='application/json',status=200):
        self.send_response(status)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Security-Policy',"default-src 'none'; connect-src 'self'; img-src blob:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'")
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path!=path or self.headers.get('Host')!=host:return self.send_error(404)
        page=(root/'ui.html').read_text('utf8')
        choices = ''.join(f'<option value="{key}">{html.escape(name)}</option>' for key, name in options.items())
        page = page.replace("<!--DEVICES-->", choices)
        if prefs.exists():
            stored=json.dumps(json.loads(prefs.read_text('utf8'))).replace('<',r'\u003c')
            page=page.replace('id="prefs">{}</script>', 'id="prefs">'+stored+'</script>',1)
        self.reply(page.encode(),'text/html')
    def do_POST(self):
        if self.path!=path or self.headers.get('Origin')!='http://'+host or self.headers.get('Host')!=host:return self.send_error(403)
        try:
            n=int(self.headers['Content-Length'])
            if not 0<n<=30000000:raise ValueError()
            if self.headers.get('X-Picker')=='save':
                if n>1000000:raise ValueError('词库过大')
                obj=json.loads(self.rfile.read(n))
                if not isinstance(obj,dict) or set(obj)!=set(('fav','custom')) or not all(isinstance(v,list) and all(isinstance(t,str) for t in v) for v in obj.values()):raise ValueError('格式错误')
                tmp=prefs.with_suffix('.'+secrets.token_hex(5)+'.tmp')
                tmp.write_text(json.dumps(obj,ensure_ascii=False),'utf8')
                tmp.replace(prefs)
                return self.reply(b'{}')
            result=predict(self.rfile.read(n),self.headers.get('X-Device','auto'))
        except ValueError as e:
            return self.reply(json.dumps(dict(error=str(e))).encode(),status=422)
        except Exception as e:
            print(type(e).__name__)
            return self.send_error(422)
        self.reply(json.dumps(result).encode())
if __name__=='__main__':
    with HTTPServer(('127.0.0.1',0),Handler) as server:
        host='127.0.0.1:'+str(server.server_port)
        url='http://'+host+path
        print('小k提示词助手 · ViT 轻量版已启动，关闭此窗口即可退出。',url,flush=True)
        if '--test' not in sys.argv:webbrowser.open(url)
        server.serve_forever()
