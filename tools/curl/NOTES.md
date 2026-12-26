# curl

A subset of curl 8.23.0, as `tools.csv` asks: GET, POST and other requests with a body from the command line, over HTTP/1.1. The top of `main.blood` lists the options. Everything else is refused with an error.

**Don't send secrets with this.** TLS comes from Blood's own package `tls`, which its authors call early and unaudited.

## How it works

- `url.blood` takes addresses apart, `link.blood` holds a connection, plain or with TLS, and `main.blood` asks and reads answers.
- TLS is version 1.3 only. Certificates are always checked, against `--cacert` or the list of the system. There is no way to turn that off, so `-k` is refused.
- A connection is used again for the next address or redirect if the server and port are the same.
- The packages are pinned in `package.lock` by their contents. `./dev setup` fetches them once, and builds have no network.

## How it is checked

`cases/curl_server.py` starts an HTTP and an HTTPS server on the loopback device, with a certificate authority made for that run. Both programs send the same random requests. No other machine is ever asked. Before results are compared, port numbers and times are replaced, and so is the original's message from OpenSSL about a connection that ends without notice.

## Behaviour worth knowing

- The exit code is that of the last address, unless a mistake in an address ends everything: that is so with `-O`, and with `-G` and data.
- A 304 makes no file with `-o`, but an empty 204 does. With `-f`, an error makes none.
- After 301, 302 and 303, a request with a body becomes a GET, unless `-X` names a method. Passwords and cookies only go to the first server.
- Warnings depend on whether `-s` came before the option that causes them.
- `-O` takes the last name in the path, even before a slash, and `curl_response` if there is none.

## Known differences

- The progress meter, which the original shows without `-s` when the output isn't a terminal, is missing. The checks always use `-s`.
- Bodies over 1 MB are sent without asking first with `Expect: 100-continue`.
- HTTP/2 isn't offered to servers that have it.
