"""Exercise only our hook with a Lua 5.1 reader double and local visitor data."""

import sys
from pathlib import Path

from lupa.lua51 import LuaRuntime

from tools.localize import DEFAULT, MOD, ROOT, STEAM, dialogue, flat


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT if DEFAULT.exists() else STEAM
    base = source / MOD
    shared = ROOT / "dist/dialogue-preview/42/media/lua/shared"
    dictionary = flat((shared / "Translate/RU/IG_UI.json").read_bytes())
    expected = {}
    for group in ("node", "pool", "question"):
        expected.update(flat((ROOT / f"translations/dialogue/{group}.json").read_bytes()))
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute("""
        ProjectALife = {VisitorText={adapters={}}, FileIO={}}
        function ProjectALife.FileIO.modReader()
            local i = 0
            return { readLine=function() i=i+1 return lines[i] end,
                     close=function() closed=true end }
        end
        function getTextOrNull(key) return dictionary[key] end
    """)
    lua.globals().dictionary = lua.table_from(dictionary)
    lua.execute("""
        ProjectALife.Text = {ui=function(en) return override or en end}
        ProjectALife.Speech = {
            gendered=function(t, sex, shell) return t, sex, shell end,
            sayLine=function(shell, t, kind) return t, shell, kind end
        }
        ProjectALife.SpeechBubbles = {
            show=function(shell, line, color, kind, uid) return line, uid end
        }
        Translator = {getLanguage=function() return {name=function() return lang end} end}
    """)
    lua.execute((shared / "ProjectALifeRU/VisitorDialogue.lua").read_text(encoding="utf8"))
    lua.execute("""
        local ui = ProjectALife.Text.ui
        lang = "EN"
        assert(ui("Ask") == "Ask")
        lang = "RU"
        assert(ui("Ask") == "Спросить" and ui("Talk") == "Поговорить")
        assert(ui("Visit") == "Навестить" and ui("Supplies") == "Припасы")
        assert(ui("Ask", nil, "other") == "Ask")
        override = "Другой перевод"
        assert(ui("Ask") == override)
        local speech = ProjectALife.Speech
        override = "Привет, {sir}. Я {name}"
        local t, sex, shell = speech.gendered("Hello", "f", 42)
        assert(t == "Привет, {g:сэр|мэм}. Я {name}" and sex == "f" and shell == 42)
        override = "Стой!"
        local line, who, kind = speech.sayLine(42, "Stop!", "alert")
        assert(line == override and who == 42 and kind == "alert")
        local bubble, uid = ProjectALife.SpeechBubbles.show(42, "Stop!", nil, "alert", 123)
        assert(bubble == override and uid == 123)
        lang = "EN"
        assert(speech.gendered("Hello") == "Hello")
        lang = "RU"
        ProjectALife.Text.ui = function() error("unavailable") end
        assert(speech.sayLine(42, "Stop!", "alert") == "Stop!")
    """)
    read = lua.eval("""function(path)
        closed=false
        local r=ProjectALife.VisitorText.adapters.reader("ProjectALifeNPCs",path,false)
        local result={}
        for i=1,#lines do result[i]=assert(r:readLine()) end
        assert(r:readLine()==nil)
        r:close()
        assert(closed)
        return table.concat(result,"\\n")
    end""")
    seen = set()
    for path in (base / "common/alife_runtime/visitors").glob("*.alife"):
        original = path.read_text(encoding="utf-8-sig").splitlines()
        lua.globals().lines = lua.table_from(original)
        name = path.relative_to(base).as_posix()
        pairs = iter(dialogue(name, "\n".join(original)))
        target = []
        for line in original:
            if line.lstrip().startswith("t."):
                key, value = next(pairs)
                line = line.removesuffix(value) + expected[key]
                seen.add(key)
            target.append(line)
        if read(name.removeprefix("common/")) != "\n".join(target):
            raise ValueError(f"Unexpected output: {name}")
    if seen != expected.keys():
        raise ValueError("Incomplete coverage")
    lua.globals().dictionary = lua.table()
    sample = ["question Q", "  t.1 Original", "end"]
    lua.globals().lines = lua.table_from(sample)
    if read("alife_runtime/visitors/questions.alife") != "\n".join(sample):
        raise ValueError("Missing translation must preserve the original")
    lua.execute("function getTextOrNull(key) error('missing') end")
    if read("alife_runtime/visitors/questions.alife") != "\n".join(sample):
        raise ValueError("Lookup failure must preserve the original")
    print("Verified visitor lines:", len(seen))


if __name__ == "__main__":
    main()
