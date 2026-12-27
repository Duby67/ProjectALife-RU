-- Some clients cache English labels before the RU dictionary is ready.
local buttons = {
    Ask = "Спросить", Talk = "Поговорить", Visit = "Навестить", Supplies = "Припасы",
    Close = "Закрыть", Leave = "Уйти", Cancel = "Отмена", Back = "Назад",
    Give = "Дать", Goodbye = "Прощай",
}
local installed
local function russian()
    return Translator.getLanguage():name() == "RU"
end
local function installButtons()
    local text = ProjectALife and ProjectALife.Text
    if not text or type(text.ui) ~= "function" or installed == text then return end
    local original = text.ui
    text.ui = function(en, vars, ctx)
        local result = original(en, vars, ctx)
        if result == en and ctx == nil and buttons[en] then
            local ok, ru = pcall(russian)
            if ok and ru then return buttons[en] end
        end
        return result
    end
    installed = text
end

local function translate(text, template)
    if type(template) ~= "string" or not string.find(template, "[A-Za-z]") then return template end
    local known, ru = pcall(russian)
    if not known or not ru then return template end
    local ok, value = pcall(text.ui, template)
    if ok and type(value) == "string" and value ~= "" then return value end
    return template
end

local speechInstalled
local function installSpeech()
    local speech = ProjectALife and ProjectALife.Speech
    local text = ProjectALife and ProjectALife.Text
    if not speech or speechInstalled == speech or type(speech.gendered) ~= "function" then return end
    if not text or type(text.ui) ~= "function" then return end
    -- Both render and the chat transcript use gendered before substituting names.
    local gendered = speech.gendered
    local forms = {
        sir = "{g:сэр|мэм}", mister = "{g:мистер|мисс}",
        he = "{g:он|она}", He = "{g:Он|Она}", him = "{g:его|её}",
        his = "{g:его|её}", hers = "{g:его|её}", himself = "{g:сам|сама}",
        Sir = "{g:Сэр|Мэм}", Mister = "{g:Мистер|Мисс}",
    }
    speech.gendered = function(template, sex, shell)
        local localized = translate(text, template)
        if localized ~= template then
            localized = string.gsub(localized, "{(%a+)}", function(token)
                return forms[token] or forms[string.lower(token)] or "{" .. token .. "}"
            end)
        end
        return gendered(localized, sex, shell)
    end
    local sayLine = speech.sayLine
    if type(sayLine) == "function" then
        speech.sayLine = function(shell, line, kind)
            return sayLine(shell, translate(text, line), kind)
        end
    end
    speechInstalled = speech
end

local bubblesInstalled
local function installBubbles()
    local bubbles = ProjectALife and ProjectALife.SpeechBubbles
    local text = ProjectALife and ProjectALife.Text
    if not bubbles or bubblesInstalled == bubbles or type(bubbles.show) ~= "function" then return end
    if not text or type(text.ui) ~= "function" then return end
    local show = bubbles.show
    bubbles.show = function(shell, line, color, kind, uid)
        return show(shell, translate(text, line), color, kind, uid)
    end
    bubblesInstalled = bubbles
end

local function install()
    installButtons()
    installSpeech()
    installBubbles()
    local pal = ProjectALife
    local text = pal and pal.VisitorText
    local io = pal and pal.FileIO
    if not text or not text.adapters or text.adapters.reader ~= nil then return end
    if not io or type(io.modReader) ~= "function" or type(getTextOrNull) ~= "function" then return end

    text.adapters.reader = function(modId, path)
        local reader = io.modReader(modId, path)
        local file = string.match(path, "^alife_runtime/visitors/([%w_]+)%.alife$")
        if not reader or not file or modId ~= "ProjectALifeNPCs" then return reader end
        local block = nil
        local proxy = {}
        function proxy:readLine()
            local line = reader:readLine()
            if not line then return line end
            if string.match(line, "^%S") then
                local kind, id = string.match(line, "^(%a+) ([%w_.]+)$")
                block = nil
                if kind == "node" or kind == "pool" or kind == "question" then
                    block = file .. "_" .. kind .. "_" .. id
                end
            elseif block then
                local prefix, field = string.match(line, "^(%s+(t%.[%w_.]+)%s+)")
                if field then
                    local key = "IGUI_PALRU_" .. string.gsub(block .. "_" .. field, "%.", "_")
                    local ok, value = pcall(getTextOrNull, key)
                    if ok and type(value) == "string" and value ~= key and
                       string.match(value, "%S") and not string.find(value, "[\r\n]") then
                        return prefix .. value
                    end
                end
            end
            return line
        end
        function proxy:close()
            if reader.close then reader:close() end
        end
        return proxy
    end
end

install()
if Events and Events.OnGameBoot then Events.OnGameBoot.Add(install) end
if Events and Events.OnGameStart then Events.OnGameStart.Add(install) end
if Events and Events.OnServerStarted then Events.OnServerStarted.Add(install) end
