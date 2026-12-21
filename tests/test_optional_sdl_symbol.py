import ast
import ctypes
from pathlib import Path

repo_root = Path(__file__).resolve().parents[1]
source = (repo_root / "reproductor-mp3" / "archivo" / "hola-audio.py").read_text(encoding="utf-8")
tree = ast.parse(source)
functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in {"bind_sdl", "error_text", "log"}]
namespace = {
    "ctypes": ctypes,
    "SDLVersion": type("SDLVersion", (ctypes.Structure,), {"_fields_": [("major", ctypes.c_uint8), ("minor", ctypes.c_uint8), ("patch", ctypes.c_uint8)]}),
    "SDLEvent": type("SDLEvent", (ctypes.Union,), {"_fields_": [("type", ctypes.c_uint32)]}),
    "SDLRect": type("SDLRect", (ctypes.Structure,), {"_fields_": [("x", ctypes.c_int), ("y", ctypes.c_int), ("w", ctypes.c_int), ("h", ctypes.c_int)]}),
}
exec(compile(ast.Module(body=functions, type_ignores=[]), "hola-audio-test", "exec"), namespace)

class OldSDL:
    def __getattr__(self, name):
        if name == "SDL_GameControllerAddMappingsFromFile":
            raise AttributeError(name)
        def function(*args):
            return 0
        return function

namespace["bind_sdl"](OldSDL())
print("bind_sdl tolerates missing optional symbol")
