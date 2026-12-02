# Matrix DevOps background

Matrix-style green code rain with DevOps buzzwords running down the streams.

| File | Size |
|------|------|
| `matrix-devops-4k.png` | 3840×2160 |
| `matrix-devops-1080p.png` | 1920×1080 |
| `matrix-devops-1080p.jpg` | 1920×1080, smallest, for the web |

Regenerate (edit `BUZZWORDS` in the script, the last argument is the random seed):

```bash
nix shell --impure --expr 'with import <nixpkgs> {}; python3.withPackages (p: [ p.pillow ])' \
  -c python3 generate.py matrix-devops.png 1999
```

The script uses macOS system fonts (Menlo, Arial Unicode).
