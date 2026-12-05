"""Zugriff auf interfaces/schnittstellen.yaml und Repo-Pfade."""
import pathlib, yaml
ROOT = pathlib.Path(__file__).resolve().parent.parent
_IF = None
def schnittstellen():
    """Gesamte Schnittstellendatei als dict (einmal geladen)."""
    global _IF
    if _IF is None:
        _IF = yaml.safe_load((ROOT / 'interfaces' / 'schnittstellen.yaml').read_text(encoding='utf-8'))
    return _IF
def S(path, default=None):
    """Wert per Punktpfad, z. B. S('rueckwand.dicke')."""
    d = schnittstellen()
    for k in path.split('.'):
        if not isinstance(d, dict) or k not in d:
            if default is not None: return default
            raise KeyError(f'schnittstellen.yaml: {path} fehlt')
        d = d[k]
    return d
def part_dir(name): return ROOT / 'parts' / name
__all__ = ['ROOT', 'schnittstellen', 'S', 'part_dir']
