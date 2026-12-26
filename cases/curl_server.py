"""curl_server.py PROGRAM FOLDER: starts an HTTP and an HTTPS server on loopback with a throwaway CA, runs the commands
in FOLDER/commands.json with PROGRAM against them, and prints what each one did. No other machine is ever asked."""
import http.server, json, os, re, shutil, ssl, subprocess, sys, threading, time
D = sys.argv[2]


def certs():
    r = lambda *a: subprocess.run(['openssl', *a], cwd=D, check=True, capture_output=True)
    r('req', '-x509', '-newkey', 'ec', '-pkeyopt', 'ec_paramgen_curve:prime256v1', '-nodes', '-keyout', 'ca.key', '-out', 'ca.pem', '-days', '30', '-subj', '/CN=Bloodbox test CA', '-addext', 'keyUsage=critical,keyCertSign')
    r('req', '-newkey', 'ec', '-pkeyopt', 'ec_paramgen_curve:prime256v1', '-nodes', '-keyout', 'leaf.key', '-out', 'leaf.csr', '-subj', '/CN=localhost')
    open(D + '/ext', 'w').write('subjectAltName=DNS:localhost,IP:127.0.0.1\nbasicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\n')
    r('x509', '-req', '-in', 'leaf.csr', '-CA', 'ca.pem', '-CAkey', 'ca.key', '-CAcreateserial', '-out', 'leaf.pem', '-days', '30', '-extfile', 'ext')
class H(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    server_version = 'test'; sys_version = ''
    def log_message(self, *a): pass
    def date_time_string(self, t=None): return 'Thu, 01 Jan 2026 00:00:00 GMT'
    def answer(self):
        n = int(self.headers.get('Content-Length') or 0); body = self.rfile.read(n); p = self.path.split('?')[0]
        if p.startswith('/echo'):
            out = (f'{self.requestline}\n' + ''.join(f'{k}: {v}\n' for k, v in self.headers.items())).encode() + b'\n' + body
            return self.send(200, out)
        if p == '/big': return self.send(200, b'0123456789abcdef' * 65536)
        if p.startswith('/status/'): return self.send(int(p[8:11]), b'status ' + p[8:11].encode() + b'\n')
        if p.startswith('/to/'):
            code, left = p[4:7], int(p[8:] or 0); self.send_response(int(code)); self.send_header('Location', f'/to/{code}/{left-1}' if left > 1 else '/echo/end'); self.send_header('Content-Length', '3'); self.end_headers(); return self.wfile.write(b'' if self.command == 'HEAD' else b'go\n')
        if p == '/chunked':
            self.send_response(200); self.send_header('Transfer-Encoding', 'chunked'); self.end_headers()
            for c in (b'first\n', b'second ' * 900, b'\nlast\n'): self.wfile.write(b'%x;x=y\r\n%b\r\n' % (len(c), c))
            return self.wfile.write(b'0\r\nX-Trailer: 1\r\n\r\n')
        if p == '/close':
            self.send_response(200); self.send_header('Connection', 'close'); self.end_headers(); self.wfile.write(b'until the end\n'); self.close_connection = True; return
        if p == '/short':
            self.send_response(200); self.send_header('Content-Length', '100'); self.end_headers(); self.wfile.write(b'too little'); self.close_connection = True; return
        if p == '/none': self.close_connection = True; return
        if p == '/slow': time.sleep(3); return self.send(200, b'slow\n')
        self.send(404, b'nothing here\n')
    def send(self, code, body):
        self.send_response(code); self.send_header('Content-Type', 'text/plain'); self.send_header('Content-Length', str(len(body))); self.end_headers()
        if self.command != 'HEAD' and code not in (204, 304): self.wfile.write(body)
    do_GET = do_POST = do_HEAD = do_PUT = do_DELETE = do_PATCH = do_OPTIONS = answer
class Q(http.server.ThreadingHTTPServer):
    def handle_error(self, *a): pass


def serve(secure):
    server = Q(('127.0.0.1', 0), H)
    if secure:
        c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        c.minimum_version = ssl.TLSVersion.TLSv1_3
        c.load_cert_chain(D + '/leaf.pem', D + '/leaf.key')
        server.socket = c.wrap_socket(server.socket, server_side=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server.server_port


def main():
    program = os.path.abspath(sys.argv[1])
    certs()
    ports = {'PLAIN': serve(False), 'TLS': serve(True)}
    for args in json.load(open(D + '/commands.json')):
        place = D + '/place'
        shutil.rmtree(place, ignore_errors=True)
        os.mkdir(place)
        for name, data in (('data.txt', b'line one\nline two\r\n\0end'), ('empty', b''), ('bad.pem', b'nothing\n')):
            open(f'{place}/{name}', 'wb').write(data)
        shutil.copy(D + '/ca.pem', place)
        filled = [re.sub('PLAIN|TLS', lambda m: str(ports[m[0]]), a) for a in args]
        env = {'PATH': os.environ['PATH'], 'HOME': '/nonexistent', 'LC_ALL': 'C'}
        done = subprocess.run([program, *filled], cwd=place, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
        made = {n: open(os.path.join(p, n), 'rb').read() for p, _, names in os.walk(place) for n in sorted(names) if n not in ('ca.pem', 'bad.pem', 'data.txt', 'empty')}
        text = repr((args, done.returncode, done.stdout, done.stderr, made))
        for name, port in ports.items():
            text = text.replace(str(port), name)
        text = re.sub(r'after [0-9]+ ms|after [0-9]+ milliseconds', 'after N ms', text)
        # The two use different TLS libraries, which say this in their own words.
        text = re.sub(r'OpenSSL SSL_read: OpenSSL/[^:]*: error:[^:]*:SSL routines::unexpected eof while reading, errno 0', 'TLS connection ended without notice', text)
        print(text, flush=True)


if __name__ == '__main__':
    main()
