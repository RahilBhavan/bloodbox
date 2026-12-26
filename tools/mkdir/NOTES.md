# mkdir

Supports every option of coreutils 9.12 except `--help` and `--version`, which are refused. Security labels are left to the system: `-Z` changes nothing, and `--context=X` warns as the original does on a system without them.

## How it works

- `kit/mode.blood` reads modes such as `755` and `u=rwx,go-w`, and says which bits they mention.
- Without `-p` and `-m`, there is one call for each folder.
- With `-p`, every folder on the way is made in turn. One that is there already counts if it is a folder or a link to one.

## Behaviour worth knowing

- With `-m`, a folder is made without write permission for others if the mode mentions set-user-ID or set-group-ID, or has the sticky bit. The mode is set afterwards only if a bit that was mentioned is still wrong. So `-m +t` gives 1755, but `-m +w` gives 777 and `-m o+w,+t` gives 1777, whatever the umask is.
- A folder inherits set-group-ID from the one it is in, unless the mode mentions that bit. A number mentions it from five digits on: `755` keeps it, `00755` doesn't.
- Folders on the way can always be written to and entered by their owner.
- Slashes at the end stay part of the name in messages. With `-p`, `a/b/.` gives `b` the usual mode, not that of `-m`.

## Floor

The run time is that of starting a process and a few system calls, so only startup says anything here.
